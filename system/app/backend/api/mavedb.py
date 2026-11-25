"""Read a MaveDB score set into the project-import schema (plan-system 3.1).

What this module does and does not do:

* It **maps**, it does not import. The rows it builds go through the ordinary import pipeline — the same validation,
  the same staged preview and the same explicit commit (FR-28). Nothing about a MaveDB dataset is trusted more than a
  file a researcher uploads by hand.
* It declares the data **incomparable with GPS ΔPSI** (`compatibility: other`). A MaveDB score is the score of its
  own assay on its own scale; calling it ΔPSI in PSI units would pool two endpoints that are not the same quantity
  (FR-30, DATA-03). Only a score set that genuinely reports ΔPSI could be declared comparable, and that is a
  judgement for whoever imports it, not for this adapter.
* Offline first: a score set already in `data/raw/mavedb` is read from disk, so the 26 CC0 sets prepared for this
  project need no network at all. Fetching a URN that is not on disk is **opt-in** (`DF_MAVEDB_FETCH=1`) and sends
  the URN alone — never a sequence, never an observation (R-3, NFR-09, CON-11).

Coordinates: MaveDB gives `hgvs_pro` on the target of the score set. Every variant is mapped onto the loaded
reference protein and kept only when the reference residue at that position is the one the variant names; the rest
are reported as unmapped rather than guessed at. One variant can produce two rows, because tiles overlap by five
residues and a position in the overlap belongs to both tiles.
"""
from __future__ import annotations

import csv
import io
import json
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

from degron_footprint.constants import AAS
from degron_footprint.errors import DomainError
from degron_footprint.validation import n_tiles, tile_bounds

# A score-set URN, which is the only thing this module ever sends anywhere.
URN = re.compile(r'^urn:mavedb:\d{8}-[a-z0-9]+-\d+$')
THREE_TO_ONE = {
    'Ala': 'A', 'Arg': 'R', 'Asn': 'N', 'Asp': 'D', 'Cys': 'C', 'Gln': 'Q', 'Glu': 'E', 'Gly': 'G', 'His': 'H',
    'Ile': 'I', 'Leu': 'L', 'Lys': 'K', 'Met': 'M', 'Phe': 'F', 'Pro': 'P', 'Ser': 'S', 'Thr': 'T', 'Trp': 'W',
    'Tyr': 'Y', 'Val': 'V',
}
# p.Met1Val — one missense substitution and nothing else
HGVS_PRO = re.compile(r'^p\.([A-Z][a-z]{2})(\d+)([A-Z][a-z]{2})$')
MAX_SCORES_BYTES = 32 * 1024 * 1024
MAX_META_BYTES = 4 * 1024 * 1024


def parse_urn(text: str) -> str:
    """The canonical URN, or a request error. Nothing else is accepted: not a URL, not a path, not a bare number."""
    value = (text or '').strip()
    if not URN.match(value):
        raise DomainError('INVALID_REQUEST',
                          'Give a MaveDB score-set URN such as "urn:mavedb:00000013-a-1". A URL or a file path is '
                          'not accepted: only the URN is ever sent anywhere.', 422, 'urn')
    return value


def urn_to_stem(urn: str) -> str:
    """The file stem the prepared snapshot uses: `urn:mavedb:00000013-a-1` → `urn_mavedb_00000013-a-1`."""
    return parse_urn(urn).replace(':', '_')


@dataclass
class Variant:
    protein_pos: int
    wt_aa: str
    mut_aa: str
    value: float | None
    row: int


@dataclass
class ScoreSet:
    urn: str
    title: str
    licence: str
    uniprot_acc: str | None
    target_name: str | None
    n_variants_declared: int | None
    variants: list[Variant] = field(default_factory=list)
    skipped: dict[str, int] = field(default_factory=dict)
    scores_sha256: str = ''
    metadata_sha256: str = ''
    source: str = 'disk'


def _licence_of(meta: dict) -> str:
    lic = meta.get('license') or {}
    return str(lic.get('shortName') or lic.get('longName') or 'unstated')


def read_score_set(metadata: bytes, scores: bytes, *, source: str = 'disk') -> ScoreSet:
    """Parse the two files MaveDB serves for a score set. No database and no network are touched here."""
    from .importer import sha256
    if len(metadata) > MAX_META_BYTES or len(scores) > MAX_SCORES_BYTES:
        raise DomainError('PAYLOAD_TOO_LARGE', 'The score set is larger than this instance reads.', 413, 'urn')
    try:
        meta = json.loads(metadata.decode('utf-8'))
    except (UnicodeDecodeError, ValueError) as exc:
        raise DomainError('IMPORT_INVALID', f'The score-set metadata is not readable JSON: {exc}.', 422, 'urn') from None
    if not isinstance(meta, dict) or not meta.get('urn'):
        raise DomainError('IMPORT_INVALID', 'The score-set metadata has no URN.', 422, 'urn')

    gene = (meta.get('targetGenes') or [{}])[0] if isinstance(meta.get('targetGenes'), list) else {}
    out = ScoreSet(
        urn=str(meta['urn']),
        title=str(meta.get('title') or meta['urn'])[:200],
        licence=_licence_of(meta),
        uniprot_acc=(str(gene.get('uniprotIdFromMappedMetadata')) if gene.get('uniprotIdFromMappedMetadata')
                     else None),
        target_name=(str(gene.get('name')) if gene.get('name') else None),
        n_variants_declared=meta.get('numVariants') if isinstance(meta.get('numVariants'), int) else None,
        metadata_sha256=sha256(metadata),
        scores_sha256=sha256(scores),
        source=source,
    )

    try:
        text = scores.decode('utf-8-sig')
    except UnicodeDecodeError:
        raise DomainError('IMPORT_INVALID', 'The score file is not UTF-8 text.', 422, 'urn') from None
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or 'hgvs_pro' not in reader.fieldnames or 'score' not in reader.fieldnames:
        raise DomainError('IMPORT_INVALID',
                          'The score file needs the MaveDB columns "hgvs_pro" and "score".', 422, 'urn')
    skipped: dict[str, int] = {}

    def skip(reason: str) -> None:
        skipped[reason] = skipped.get(reason, 0) + 1

    for i, row in enumerate(reader, start=2):
        hgvs = (row.get('hgvs_pro') or '').strip()
        if not hgvs or hgvs == 'NA':
            skip('no_protein_variant')
            continue
        m = HGVS_PRO.match(hgvs)
        if not m:
            # synonymous (p.Met1=), a stop (p.Met1Ter), a multi-variant (p.[…;…]) or a form this reader does not read
            skip('not_a_single_missense')
            continue
        wt, pos, mut = THREE_TO_ONE.get(m.group(1)), int(m.group(2)), THREE_TO_ONE.get(m.group(3))
        if wt is None or mut is None or wt not in AAS or mut not in AAS:
            skip('non_standard_residue')
            continue
        if wt == mut:
            skip('not_a_single_missense')
            continue
        raw = (row.get('score') or '').strip()
        value: float | None
        if raw in ('', 'NA', 'NaN', 'nan'):
            value = None                              # kept, with a reason: never read as zero (api-spec §6)
        else:
            try:
                value = float(raw)
            except ValueError:
                skip('score_not_a_number')
                continue
            if value != value or value in (float('inf'), float('-inf')):
                skip('score_not_finite')
                continue
        out.variants.append(Variant(protein_pos=pos, wt_aa=wt, mut_aa=mut, value=value, row=i))
    out.skipped = skipped
    return out


@dataclass
class Mapping:
    csv_bytes: bytes
    metadata: dict[str, Any]
    report: dict[str, Any]


def to_import_csv(score_set: ScoreSet, reference: tuple[str, str] | None, *,
                  now: datetime | None = None) -> Mapping:
    """Turn a parsed score set into a file the ordinary import pipeline validates.

    `reference` is `(uniprot_release, sequence)` of the score set's protein in this instance, as
    `datasets.protein_lookup` returns it. Without it nothing can be mapped onto tiles, and the caller is told which
    accession it would need rather than being given a half-mapped file.
    """
    if score_set.uniprot_acc is None:
        raise DomainError('IMPORT_INVALID',
                          f'Score set {score_set.urn} names no UniProt accession, so its positions cannot be placed '
                          f'on a protein of this instance.', 422, 'urn')
    if reference is None:
        raise DomainError('IMPORT_INVALID',
                          f'Score set {score_set.urn} is mapped to {score_set.uniprot_acc}, which is not in the '
                          f'loaded reference of this instance. Load that protein first, or import the score file by '
                          f'hand against a protein you do have.', 422, 'urn')
    release, seq = reference
    total_tiles = n_tiles(len(seq))
    stamp = (now or datetime.now(UTC)).replace(microsecond=0)

    rows: list[list[str]] = []
    counts = {'variants_read': len(score_set.variants), 'mapped': 0, 'rows': 0, 'missing_value': 0,
              'reference_mismatch': 0, 'outside_every_tile': 0, 'outside_protein': 0}
    for v in score_set.variants:
        if v.protein_pos > len(seq):
            counts['outside_protein'] += 1
            continue
        if seq[v.protein_pos - 1] != v.wt_aa:
            counts['reference_mismatch'] += 1
            continue
        placed = False
        for n in range(1, total_tiles + 1):
            start, end = tile_bounds(n)
            if not start <= v.protein_pos <= end:
                continue
            placed = True
            counts['rows'] += 1
            if v.value is None:
                counts['missing_value'] += 1
            rows.append([
                f'{score_set.uniprot_acc}_t{n}',                      # peptide_id
                seq[start - 1:end],                                   # wt_sequence, straight from the reference
                str(v.protein_pos - start + 1),                       # position inside the tile
                v.wt_aa, v.mut_aa,
                '' if v.value is None else repr(v.value),
                'mavedb',                                             # one declared replicate id
                '' if v.value is not None else 'reported without a score in the score set',
                score_set.uniprot_acc, release, str(start),
            ])
        if placed:
            counts['mapped'] += 1
        else:
            counts['outside_every_tile'] += 1

    buf = io.StringIO(newline='')
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(['peptide_id', 'wt_sequence', 'position', 'wt_aa', 'mut_aa', 'observed_value', 'replicate_id',
                'missing_reason', 'uniprot_id', 'reference_release', 'start_pos'])
    w.writerows(rows)

    metadata = {
        'name': score_set.title,
        'assay': f'MaveDB score set {score_set.urn}' + (f' ({score_set.target_name})' if score_set.target_name else ''),
        'endpoint': 'mavedb_score',
        'units': 'score of the score set (arbitrary)',
        'source': f'MaveDB {score_set.urn}; licence {score_set.licence}; read from {score_set.source} on '
                  f'{stamp.isoformat()}',
        'reference_description': f'{score_set.uniprot_acc} ({release}), every full 28-residue tile covering a mapped '
                                 f'position',
        # FR-30, DATA-03: a MaveDB score is not GPS ΔPSI, so the comparison must keep it separate.
        'compatibility': 'other',
        'rights_note': f'MaveDB {score_set.urn}, licence {score_set.licence}. Imported into this project only; it is '
                       f'not reference data and is not used for training (R-7, NFR-13).',
    }
    report = {
        'urn': score_set.urn, 'title': score_set.title, 'licence': score_set.licence,
        'uniprot_acc': score_set.uniprot_acc, 'reference_release': release, 'source': score_set.source,
        'read_at': stamp.isoformat(),
        'scores_sha256': score_set.scores_sha256, 'metadata_sha256': score_set.metadata_sha256,
        'n_variants_declared': score_set.n_variants_declared,
        'counts': counts, 'skipped': score_set.skipped,
        'note': 'The score of a MaveDB set is the score of its own assay on its own scale; it is imported as an '
                'incomparable endpoint, so a comparison reports it separately and never pools it with GPS ΔPSI.',
    }
    return Mapping(csv_bytes=buf.getvalue().encode(), metadata=metadata, report=report)


# ------------------------------------------------------------------------------------------------ reading a score set

def read_from_dir(urn: str, directory: Path) -> tuple[bytes, bytes]:
    """The prepared snapshot on disk: `<stem>.json` and `<stem>.scores.csv`. The URN alone decides the file name."""
    stem = urn_to_stem(urn)
    meta_path, scores_path = directory / f'{stem}.json', directory / f'{stem}.scores.csv'
    if not meta_path.is_file() or not scores_path.is_file():
        raise FileNotFoundError(stem)
    return meta_path.read_bytes(), scores_path.read_bytes()


def fetch(urn: str, base_url: str, timeout: float) -> tuple[bytes, bytes]:
    """Ask MaveDB for one score set. Sends the URN and nothing else (R-3); only called when fetching is enabled."""
    from urllib.request import Request, urlopen
    safe = quote(parse_urn(urn), safe='')
    out: list[bytes] = []
    for path in (f'/score-sets/{safe}', f'/score-sets/{safe}/scores'):
        req = Request(f'{base_url.rstrip("/")}{path}', headers={'Accept': '*/*'})
        with urlopen(req, timeout=timeout) as resp:          # noqa: S310 - the URL is built from a validated URN
            out.append(resp.read(MAX_SCORES_BYTES + 1))
    if any(len(b) > MAX_SCORES_BYTES for b in out):
        raise DomainError('PAYLOAD_TOO_LARGE', 'The score set is larger than this instance reads.', 413, 'urn')
    return out[0], out[1]


def load(urn: str, *, directory: Path | None, fetch_enabled: bool, base_url: str, timeout: float) -> ScoreSet:
    """Disk first, network only with permission. The error says which setting would allow it."""
    urn = parse_urn(urn)
    if directory is not None:
        try:
            meta, scores = read_from_dir(urn, directory)
            return read_score_set(meta, scores, source=f'the prepared snapshot in {directory.name}')
        except FileNotFoundError:
            pass
        except OSError as exc:
            raise DomainError('IMPORT_INVALID', f'The prepared score set could not be read: {exc}.', 422,
                              'urn') from None
    if not fetch_enabled:
        raise DomainError(
            'IMPORT_INVALID',
            f'Score set {urn} is not among the prepared ones on this computer, and this instance does not reach '
            f'MaveDB. Set DF_MAVEDB_FETCH=1 to allow it; the request then sends the URN alone and nothing else.',
            422, 'urn')
    try:
        meta, scores = fetch(urn, base_url, timeout)
    except DomainError:
        raise
    except Exception as exc:                                  # a network failure is not a server fault
        raise DomainError('SERVICE_UNAVAILABLE',
                          f'MaveDB could not be reached for {urn}: {type(exc).__name__}.', 503, 'urn') from None
    return read_score_set(meta, scores, source='MaveDB')


__all__ = ['Mapping', 'ScoreSet', 'Variant', 'fetch', 'load', 'parse_urn', 'read_from_dir', 'read_score_set',
           'to_import_csv', 'urn_to_stem']
