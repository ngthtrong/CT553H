"""Prepare the AlphaFold structure store on this computer (plan-system 2.5).

    PYTHONPATH=backend python -m etl.fetch_alphafold --db <url> --set measured

Downloads one predicted model per protein from AlphaFold DB (CC BY 4.0) into `data/raw/alphafold-<date>/`, stores it
gzipped, and writes a `manifest.json` that pins the SHA-256 of every file together with the AlphaFold version, the
model date and the sequence the model was built on.

**The sequence rule, as in plan-system 2.4.** A residue number only means something against the sequence it was
assigned on. A model is therefore marked usable **only** when it is a single full-length entry whose sequence is
byte-for-byte identical to the one this service serves. A fragment, a model of another sequence version and a
protein AlphaFold does not hold are each recorded with a reason and left unusable — never stretched, offset or
trimmed to fit.

It sends one accession per request and nothing else (R-3). It is resumable: a file already on disk whose hash
matches the manifest is not downloaded again. It never writes outside the output directory.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
APP_DIR = HERE.parent
sys.path.insert(0, str(APP_DIR / 'backend'))

API = 'https://alphafold.ebi.ac.uk/api/prediction'
# A generic client name: it identifies the program, not the person running it.
USER_AGENT = 'degron-footprint-etl/0.1'
MAX_MODEL_BYTES = 64 * 1024 * 1024
LICENCE = 'CC BY 4.0'
CITATION = ('Jumper et al. 2021, Nature 596:583-589; Varadi et al. 2024, Nucleic Acids Research 52:D368-D375 '
            '(AlphaFold Protein Structure Database)')


def find_topic() -> Path:
    for p in HERE.parents:
        if (p / 'data' / 'README.md').exists():
            return p
    raise SystemExit('cannot find the repository root (marker data/README.md)')


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def get(url: str, *, timeout: float, limit: int) -> bytes:
    req = urllib.request.Request(url, headers={'Accept': '*/*', 'User-Agent': USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:   # noqa: S310 - https URL from the AlphaFold API
        data = resp.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f'response larger than {limit} bytes')
    return data


def read_accession_file(path: Path) -> dict[str, str]:
    """{accession: sequence} from a TSV of `accession<TAB>sequence`, so the script can run where the database is
    not reachable from the host (the production compose publishes no database port)."""
    out: dict[str, str] = {}
    for n, line in enumerate(path.read_text(encoding='utf-8').splitlines(), start=1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split('\t')
        if len(parts) != 2 or not parts[0] or not parts[1].isalpha():
            raise SystemExit(f'{path}:{n}: expected `accession<TAB>sequence`')
        out[parts[0]] = parts[1].upper()
    if not out:
        raise SystemExit(f'{path}: no accession read')
    return dict(sorted(out.items()))


def reference_sequences(db_url: str, which: str, accessions: list[str]) -> dict[str, str]:
    """{accession: sequence} of the proteins to prepare, read from the loaded reference."""
    from sqlalchemy import select

    from db.models import MeasuredCell, Protein, Tile
    from db.session import make_engine
    eng = make_engine(db_url)
    with eng.connect() as c:
        if which == 'measured':
            q = select(Protein.uniprot_acc, Protein.sequence).where(Protein.uniprot_acc.in_(
                select(Tile.uniprot_acc).join(MeasuredCell, MeasuredCell.tile_id == Tile.tile_id).distinct()))
        elif which == 'list':
            if not accessions:
                raise SystemExit('--set list needs at least one --acc')
            q = select(Protein.uniprot_acc, Protein.sequence).where(Protein.uniprot_acc.in_(accessions))
        else:
            raise SystemExit(f'unknown --set {which!r}')
        rows = {a: s for a, s in c.execute(q)}
    eng.dispose()
    if which == 'list':
        missing = sorted(set(accessions) - set(rows))
        if missing:
            raise SystemExit(f'not in the loaded reference: {", ".join(missing)}')
    return dict(sorted(rows.items()))


def entry_for(acc: str, reference: str, timeout: float) -> tuple[dict | None, str | None]:
    """(the usable full-length entry, reason it is not usable). Only one of the two is set."""
    try:
        payload = json.loads(get(f'{API}/{acc}', timeout=timeout, limit=4 * 1024 * 1024))
    except urllib.error.HTTPError as exc:
        return None, ('absent_from_alphafold' if exc.code == 404 else f'api_http_{exc.code}')
    except Exception as exc:
        return None, f'api_error_{type(exc).__name__}'
    if not isinstance(payload, list) or not payload:
        return None, 'api_empty'
    # The API answers with the canonical entry **and** one per isoform (`AF-<acc>-2-F1`, `-3-F1`, …). Only the
    # canonical one is about the sequence this service serves; an isoform model has its own numbering.
    canonical = [e for e in payload if e.get('entryId') == f'AF-{acc}-F1']
    if not canonical:
        # No `-F1` covering the whole protein: AlphaFold predicted it in fragments, and stitching them here would
        # invent coordinates.
        return None, f'no_canonical_entry_{len(payload)}_offered'
    e = canonical[0]
    seq = e.get('uniprotSequence') or ''
    if e.get('uniprotStart') != 1 or e.get('uniprotEnd') != len(reference):
        return None, 'partial_coverage'
    if seq != reference:
        return None, 'sequence_differs_from_reference'
    return e, None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--db', default='sqlite:///./degron.db', help='reference database to read accessions from')
    ap.add_argument('--set', dest='which', default='measured', choices=['measured', 'list'],
                    help='measured = every protein that has measured cells; list = the --acc values')
    ap.add_argument('--acc', action='append', default=[], help='accession (repeatable), with --set list')
    ap.add_argument('--accessions-file', type=Path,
                    help='TSV `accession<TAB>sequence` to use instead of the database')
    ap.add_argument('--out', type=Path, help='output directory (default: data/raw/alphafold-<today>)')
    ap.add_argument('--timeout', type=float, default=60.0)
    ap.add_argument('--pause', type=float, default=0.25, help='seconds between requests')
    ap.add_argument('--limit', type=int, help='stop after this many proteins (for a trial run)')
    a = ap.parse_args(argv)

    topic = find_topic()
    out = a.out or (topic / 'data' / 'raw' / f'alphafold-{date.today().isoformat()}')
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / 'manifest.json'
    manifest: dict[str, Any] = json.loads(manifest_path.read_text()) if manifest_path.is_file() else {}
    entries: dict[str, Any] = manifest.get('proteins', {})

    seqs = (read_accession_file(a.accessions_file) if a.accessions_file
            else reference_sequences(a.db, a.which, a.acc))
    todo = list(seqs.items())[: a.limit] if a.limit else list(seqs.items())
    print(f'{len(todo)} protein(s) -> {out}', flush=True)

    done = 0
    for acc, reference in todo:
        done += 1
        prev = entries.get(acc)
        if prev and prev.get('state') == 'usable':
            f = out / prev['file']
            if f.is_file() and sha256_bytes(f.read_bytes()) == prev['sha256_gz']:
                continue                                     # already here and unchanged: do not ask again
        entry, reason = entry_for(acc, reference, a.timeout)
        if entry is None:
            entries[acc] = {'state': 'unusable', 'reason': reason, 'checked_on': datetime.now(UTC).isoformat()}
            print(f'[{done}/{len(todo)}] {acc}: {reason}', flush=True)
            time.sleep(a.pause)
            continue
        try:
            cif = get(entry['cifUrl'], timeout=a.timeout, limit=MAX_MODEL_BYTES)
        except Exception as exc:
            entries[acc] = {'state': 'unusable', 'reason': f'download_error_{type(exc).__name__}',
                            'checked_on': datetime.now(UTC).isoformat()}
            print(f'[{done}/{len(todo)}] {acc}: download failed ({type(exc).__name__})', flush=True)
            time.sleep(a.pause)
            continue
        name = f'{entry["entryId"]}-model_v{entry["latestVersion"]}.cif.gz'
        blob = gzip.compress(cif, mtime=0)                   # mtime 0: the same input gives the same bytes
        (out / name).write_bytes(blob)
        entries[acc] = {
            'state': 'usable',
            'file': name,
            'entry_id': entry['entryId'],
            'alphafold_version': entry['latestVersion'],
            'model_created': entry.get('modelCreatedDate'),
            'global_plddt': entry.get('globalMetricValue'),
            'fraction_plddt_very_low': entry.get('fractionPlddtVeryLow'),
            'fraction_plddt_low': entry.get('fractionPlddtLow'),
            'fraction_plddt_confident': entry.get('fractionPlddtConfident'),
            'fraction_plddt_very_high': entry.get('fractionPlddtVeryHigh'),
            'residues': len(reference),
            'sequence_sha256': sha256_bytes(reference.encode()),
            'sha256_cif': sha256_bytes(cif),
            'sha256_gz': sha256_bytes(blob),
            'bytes_cif': len(cif),
            'bytes_gz': len(blob),
            'retrieved_on': datetime.now(UTC).isoformat(),
            'source_url': entry['cifUrl'],
        }
        print(f'[{done}/{len(todo)}] {acc}: {len(cif)} B -> {len(blob)} B gz, pLDDT {entry.get("globalMetricValue")}',
              flush=True)
        manifest_path.write_text(json.dumps(
            {'source': 'AlphaFold Protein Structure Database', 'api': API, 'license_name': LICENCE,
             'citation': CITATION, 'reference_release': 'uniprot 2026_03',
             'sequence_rule': 'a model is usable only when it is a single full-length entry whose sequence is '
                              'byte-for-byte identical to the reference sequence served by this application; '
                              'nothing is offset, stretched or trimmed',
             'updated_on': datetime.now(UTC).isoformat(), 'proteins': entries}, indent=1, sort_keys=True) + '\n')
        time.sleep(a.pause)

    manifest_path.write_text(json.dumps(
        {'source': 'AlphaFold Protein Structure Database', 'api': API, 'license_name': LICENCE,
         'citation': CITATION, 'reference_release': 'uniprot 2026_03',
         'sequence_rule': 'a model is usable only when it is a single full-length entry whose sequence is '
                          'byte-for-byte identical to the reference sequence served by this application; '
                          'nothing is offset, stretched or trimmed',
         'updated_on': datetime.now(UTC).isoformat(), 'proteins': entries}, indent=1, sort_keys=True) + '\n')
    usable = sum(1 for v in entries.values() if v.get('state') == 'usable')
    total_gz = sum(v.get('bytes_gz', 0) for v in entries.values())
    print(f'done: {usable} usable of {len(entries)} recorded, {total_gz / 1e6:.1f} MB gzipped', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
