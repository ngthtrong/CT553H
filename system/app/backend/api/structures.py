"""The AlphaFold structure store on this computer (plan-system 2.5).

Predicted models are files, not table rows: a manifest written by `etl/fetch_alphafold.py` pins the SHA-256, the
AlphaFold version and the sequence each model was built on, and this module reads it. There is no migration,
because nothing here is queried, joined or compared across proteins — the same reason the project package (3.6)
added no table.

**The rule this module exists to enforce.** A residue number of a predicted model means something only against the
sequence the model was built on. A model is served **only** when it is a single full-length entry whose sequence
is byte-for-byte identical to the one this service serves; every other case is reported with its reason and no
model is returned. Nothing is offset, stretched or trimmed to make a model fit (the same discipline as the feature
layer of 2.4).

Disk first, network only with permission: `DF_ALPHAFOLD_FETCH` is off by default, and when it is on the request
carries one accession and nothing else (R-3, CON-11).
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ACC_RE = re.compile(r'^([OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2})$')
API_BASE = 'https://alphafold.ebi.ac.uk/api/prediction'
MAX_MODEL_BYTES = 64 * 1024 * 1024
USER_AGENT = 'degron-footprint/0.1'          # the program, never the person running it

ATTRIBUTION = ('AlphaFold Protein Structure Database (Jumper et al. 2021, Nature 596:583-589; '
               'Varadi et al. 2024, NAR 52:D368-D375), CC BY 4.0')
DISCLAIMER = ('AlphaFold models are predictions, not experimental structures. A region with pLDDT below 70 is not '
              'reliable and must not be read as a conformation.')

# What the manifest's `reason` means to a caller. Anything unknown becomes `sequence_not_comparable`, which is the
# conservative answer: no model is shown.
REASON_STATE = {
    'absent_from_alphafold': 'absent_from_alphafold',
    'partial_coverage': 'sequence_not_comparable',
    'sequence_differs_from_reference': 'sequence_not_comparable',
    'no_canonical_entry': 'sequence_not_comparable',
}
REASON_TEXT = {
    'absent_from_alphafold': 'AlphaFold holds no prediction for this accession.',
    'partial_coverage': 'The AlphaFold model covers only part of this protein, so its residue numbers do not '
                        'correspond to the tiles. No model is shown and nothing was stretched to fit.',
    'sequence_differs_from_reference': 'The AlphaFold model was built on a different sequence from the one served '
                                       'here, so its residue numbers do not correspond to the tiles. No model is '
                                       'shown and nothing was offset to fit.',
    'no_canonical_entry': 'This protein is long enough that AlphaFold predicts it in overlapping fragments rather '
                          'than as one model. Joining the fragments would invent coordinates, so no model is '
                          'shown.',
}


def reason_key(reason: str) -> str:
    """The manifest records how many entries were offered (`no_canonical_entry_10_offered`); the reader needs the
    kind, not the count."""
    return 'no_canonical_entry' if reason.startswith('no_canonical_entry') else reason
NOT_PREPARED = ('This protein is not among the structures prepared on this computer, and this instance does not '
                'reach AlphaFold. Set DF_ALPHAFOLD_FETCH=1 to allow it; the request then sends the accession '
                'alone and nothing else.')


@dataclass(frozen=True)
class StructureEntry:
    """One usable model: where its bytes are and what they are."""
    accession: str
    file: Path
    entry_id: str
    alphafold_version: int
    model_created: str | None
    global_plddt: float | None
    plddt_fractions: dict[str, float]
    residues: int
    sequence_sha256: str
    sha256_gz: str


class StructureStore:
    """Reads the prepared directory. Constructed per request; the manifest is small and re-read so that a download
    performed while the service runs is picked up without a restart."""

    def __init__(self, directory: Path | None) -> None:
        self.directory = directory

    @property
    def configured(self) -> bool:
        return self.root is not None

    @property
    def root(self) -> Path | None:
        """The store directory when it exists, else None. A property so mypy can narrow it at each use."""
        d = self.directory
        return d if d is not None and d.is_dir() else None

    def _manifest(self) -> dict[str, Any]:
        root = self.root
        if root is None:
            return {}
        path = root / 'manifest.json'
        if not path.is_file():
            return {}
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}

    def record(self, accession: str) -> dict[str, Any] | None:
        proteins = self._manifest().get('proteins')
        if not isinstance(proteins, dict):
            return None
        row = proteins.get(accession)
        return row if isinstance(row, dict) else None

    def entry(self, accession: str, reference_sequence: str) -> StructureEntry | None:
        """The usable model for this protein, or None. The recorded sequence hash is checked against the sequence
        served **now**, so a reference reloaded since the download cannot silently change what the model means."""
        row = self.record(accession)
        root = self.root
        if not row or row.get('state') != 'usable' or root is None:
            return None
        if row.get('sequence_sha256') != hashlib.sha256(reference_sequence.encode()).hexdigest():
            return None
        name = str(row.get('file') or '')
        if not name or '/' in name or '\\' in name or name.startswith('.'):
            return None                                       # the manifest names a file inside the store, nothing else
        path = root / name
        if not path.is_file():
            return None
        fr = {k: row.get(f'fraction_plddt_{k}') for k in ('very_low', 'low', 'confident', 'very_high')}
        return StructureEntry(
            accession=accession, file=path, entry_id=str(row.get('entry_id') or ''),
            alphafold_version=int(row.get('alphafold_version') or 0),
            model_created=row.get('model_created'), global_plddt=row.get('global_plddt'),
            plddt_fractions={k: float(v) for k, v in fr.items() if isinstance(v, (int, float))},
            residues=int(row.get('residues') or 0), sequence_sha256=str(row.get('sequence_sha256') or ''),
            sha256_gz=str(row.get('sha256_gz') or ''))

    def state(self, accession: str, reference_sequence: str) -> tuple[str, str | None]:
        """(state, reason) for the metadata endpoint, with the four 'nothing to show' cases kept apart."""
        if not self.configured:
            return 'source_unavailable', 'No structure store is configured in this deployment.'
        if self.entry(accession, reference_sequence) is not None:
            return 'available', None
        row = self.record(accession)
        if row is None:
            return 'not_prepared', NOT_PREPARED
        if row.get('state') == 'usable':
            # Recorded as usable but unreadable now: the file is gone, or the reference sequence changed under it.
            return 'sequence_not_comparable', (
                'A model was prepared for this protein, but it no longer matches the sequence served here or its '
                'file is missing. Run the download script again.')
        key = reason_key(str(row.get('reason') or ''))
        return REASON_STATE.get(key, 'sequence_not_comparable'), REASON_TEXT.get(
            key, f'No usable model is prepared for this protein ({key or "unknown reason"}).')


def fetch(accession: str, *, base_url: str, timeout: float) -> tuple[bytes, dict[str, Any]]:
    """Ask AlphaFold for one model. Sends the accession and nothing else (R-3); only called when fetching is on.

    Returns the mmCIF bytes and the API entry. The caller still applies the sequence rule: this function does not
    decide that a model may be shown.
    """
    from urllib.request import Request, urlopen
    if not ACC_RE.match(accession):
        raise ValueError('not an accession')
    req = Request(f'{base_url.rstrip("/")}/{accession}', headers={'Accept': '*/*', 'User-Agent': USER_AGENT})
    with urlopen(req, timeout=timeout) as resp:               # noqa: S310 - https URL built from a checked accession
        payload = json.loads(resp.read(4 * 1024 * 1024 + 1))
    entries = [e for e in payload if isinstance(e, dict) and e.get('entryId') == f'AF-{accession}-F1']
    if not entries:
        raise FileNotFoundError(accession)
    entry = entries[0]
    url = str(entry.get('cifUrl') or '')
    if not url.startswith(f'{base_url.split("/api/")[0]}/files/'):
        raise ValueError('the API offered a model from an unexpected location')
    req = Request(url, headers={'Accept': '*/*', 'User-Agent': USER_AGENT})
    with urlopen(req, timeout=timeout) as resp:               # noqa: S310 - URL checked against the API host above
        cif = resp.read(MAX_MODEL_BYTES + 1)
    if len(cif) > MAX_MODEL_BYTES:
        raise ValueError('model larger than this instance reads')
    return cif, entry


__all__ = ['ACC_RE', 'API_BASE', 'ATTRIBUTION', 'DISCLAIMER', 'NOT_PREPARED', 'StructureEntry', 'StructureStore',
           'fetch', 'reason_key']
