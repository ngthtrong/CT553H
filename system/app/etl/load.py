"""ETL: load the reference database from data (db-design.md §7).

    PYTHONPATH=backend python -m etl.load --db sqlite:///.data/dev.db [--clinvar-scope in-tiles]

Idempotent: every table is synchronised by natural key; a second run with unchanged inputs inserts and updates
nothing and says so in the report. It never modifies the data directory. It aborts, loading nothing from a file,
if the file's SHA-256 differs from sources.yaml or if its source may not be redistributed.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
import uuid
from collections import Counter
from collections.abc import Iterable, Iterator
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import numpy as np
import yaml
from sqlalchemy import Connection, Table, and_, bindparam, delete, insert, select, text, update

HERE = Path(__file__).resolve().parent
APP_DIR = HERE.parent
sys.path.insert(0, str(APP_DIR / 'backend'))

from db.models import Base  # noqa: E402
from db.session import make_engine  # noqa: E402
from degron_footprint.features import feature_matrix  # noqa: E402
from degron_footprint.gate_r3 import GATE_CARD, R3Gate, card_for  # noqa: E402
from degron_footprint.model import sha256_file  # noqa: E402
from degron_footprint.sources import BLOCKED_SOURCE_IDS  # noqa: E402
from degron_footprint.validation import is_scorable, n_tiles  # noqa: E402

T = Base.metadata.tables
BATCH = 10_000


class EtlError(Exception):
    """A rule of the ETL was broken; nothing from the offending file is loaded."""


class LicenceBlock(EtlError):
    pass


class HashMismatch(EtlError):
    pass


# ------------------------------------------------------------------ configuration
def find_topic() -> Path:
    for p in HERE.parents:
        if (p / 'data' / 'README.md').exists():
            return p
    raise EtlError('cannot find repository root (marker data/README.md)')


def load_config(sources_path: Path, params_path: Path) -> tuple[dict, dict]:
    sources = yaml.safe_load(sources_path.read_text(encoding='utf-8'))['sources']
    params = yaml.safe_load(params_path.read_text(encoding='utf-8'))
    return {s['source_id']: s for s in sources}, params


def file_of(sources: dict, role: str) -> tuple[dict, dict]:
    """(source, file entry) that provides `role`."""
    for s in sources.values():
        for f in s.get('files', []):
            if f['role'] == role:
                return s, f
    raise EtlError(f'no source provides role {role!r}')


def git_commit(repo: Path) -> str:
    try:
        head = subprocess.run(['git', '-C', str(repo), 'rev-parse', '--short', 'HEAD'], capture_output=True,
                              text=True, timeout=10).stdout.strip() or 'unknown'
        dirty = subprocess.run(['git', '-C', str(repo), 'status', '--porcelain', '--', str(APP_DIR)],
                               capture_output=True, text=True, timeout=10).stdout.strip()
        return head + ('-dirty' if dirty else '')
    except Exception:
        return 'unknown'


# ------------------------------------------------------------------ synchronisation
def _clean(v: Any) -> Any:
    if isinstance(v, float) and v != v:
        return None
    return v


def sync(conn: Connection, table: Table, keys: list[str], rows: list[dict], compare: list[str]) -> Counter:
    """Insert missing rows, update changed ones, leave equal ones. Returns Counter(inserted, updated, unchanged)."""
    out: Counter = Counter()
    if not rows:
        return out
    kcols = [table.c[k] for k in keys]
    ccols = [table.c[c] for c in compare]
    existing: dict[tuple, tuple] = {}
    if len(keys) == 1:
        keyvals = [r[keys[0]] for r in rows]
        for i in range(0, len(keyvals), 5000):
            chunk = keyvals[i:i + 5000]
            for rec in conn.execute(select(*kcols, *ccols).where(kcols[0].in_(chunk))):
                existing[tuple(rec[:1])] = tuple(rec[1:])
    else:
        # composite key: restrict by the first key column, then filter in Python
        first = sorted({r[keys[0]] for r in rows})
        for i in range(0, len(first), 5000):
            chunk = first[i:i + 5000]
            for rec in conn.execute(select(*kcols, *ccols).where(kcols[0].in_(chunk))):
                existing[tuple(rec[:len(keys)])] = tuple(rec[len(keys):])
    ins, upd = [], []
    for r in rows:
        k = tuple(r[c] for c in keys)
        new = tuple(_clean(r[c]) for c in compare)
        old = existing.get(k)
        if old is None:
            ins.append({**r, **{c: _clean(r[c]) for c in compare}})
        elif tuple(_normalise(o) for o in old) != tuple(_normalise(n) for n in new):
            upd.append(r)
        else:
            out['unchanged'] += 1
    for i in range(0, len(ins), BATCH):
        conn.execute(table.insert(), ins[i:i + BATCH])
    if upd:
        stmt = (table.update().where(and_(*[table.c[k] == bindparam('b_' + k) for k in keys]))
                .values({c: bindparam(c) for c in compare}))
        for i in range(0, len(upd), BATCH):
            conn.execute(stmt, [{**{c: _clean(r[c]) for c in compare}, **{'b_' + k: r[k] for k in keys}}
                                for r in upd[i:i + BATCH]])
    out['inserted'] += len(ins)
    out['updated'] += len(upd)
    return out


def _normalise(v: Any) -> Any:
    if isinstance(v, datetime):
        return v.replace(tzinfo=UTC) if v.tzinfo is None else v.astimezone(UTC)
    if isinstance(v, str):
        return v.rstrip(' ') if len(v) in (1, 28, 64) else v      # CHAR(n) columns come back padded on some servers
    return v


class Report:
    def __init__(self) -> None:
        self.tables: dict[str, dict[str, int]] = {}
        self.notes: dict[str, Any] = {}

    def add(self, name: str, c: Counter) -> None:
        cur = Counter(self.tables.get(name, {}))
        cur.update(c)
        self.tables[name] = {k: int(v) for k, v in cur.items()}

    def changed(self) -> int:
        return sum(v.get('inserted', 0) + v.get('updated', 0) for v in self.tables.values())


# ------------------------------------------------------------------ step 0: gate
def gate(conn: Connection, etl_run_id: int, sources: dict, topic: Path, roles: Iterable[str],
         report: Report) -> dict[str, Path]:
    """Hash every input of the requested roles; refuse blocked sources. Returns role -> verified path."""
    paths: dict[str, Path] = {}
    checks = []
    for role in roles:
        src, f = file_of(sources, role)
        if not src.get('redistribution_ok', False) or src['source_id'] in BLOCKED_SOURCE_IDS:
            raise LicenceBlock(f"source {src['source_id']!r} may not be redistributed; refusing to load role {role!r}")
        path = (topic / 'data' / f['path']).resolve() if not f['path'].startswith('../') \
            else (topic / 'data' / f['path']).resolve()
        if not path.is_file():
            raise EtlError(f'input file missing: {f["path"]}')
        actual = sha256_file(path)
        expected = f.get('sha256')
        checks.append((src['source_id'], f['path'], expected or actual, actual))
        if expected and expected != actual:
            for sid, p, e, a in checks:
                conn.execute(T['etl_input'].insert().values(
                    etl_run_id=etl_run_id, source_id=sid, file_path=p, sha256_expected=e, sha256_actual=a))
            raise HashMismatch(f'{f["path"]}: expected {expected[:12]}…, found {actual[:12]}…')
        paths[role] = path
    for sid, p, e, a in checks:
        conn.execute(T['etl_input'].insert().values(
            etl_run_id=etl_run_id, source_id=sid, file_path=p, sha256_expected=e, sha256_actual=a))
    report.notes['inputs_verified'] = [{'file': p, 'sha256': a} for _, p, _, a in checks]
    return paths


# ------------------------------------------------------------------ step 1: data_source
def step_sources(conn: Connection, sources: dict, report: Report) -> None:
    rows = []
    for s in sources.values():
        sha = next((f.get('sha256') for f in s.get('files', []) if f.get('sha256')), None)
        rows.append({
            'source_id': s['source_id'], 'name': s['name'], 'version': s['version'], 'citation': s['citation'],
            'url': s.get('url'), 'license_name': s['license_name'], 'license_class': s['license_class'],
            'redistribution_ok': bool(s['redistribution_ok']), 'attribution_text': s['attribution_text'],
            'disclaimer_text': s.get('disclaimer_text'), 'sha256': sha,
            'retrieved_on': date.fromisoformat(str(s['retrieved_on'])) if s.get('retrieved_on') else None})
    cols = ['name', 'version', 'citation', 'url', 'license_name', 'license_class', 'redistribution_ok',
            'attribution_text', 'disclaimer_text', 'sha256', 'retrieved_on']
    report.add('data_source', sync(conn, T['data_source'], ['source_id'], rows, cols))


# ------------------------------------------------------------------ step 2: protein
def read_fasta(path: Path) -> Iterator[tuple[str, str, str | None, str | None]]:
    """-> (accession, sequence, gene, protein name). Rejects duplicate accessions."""
    acc: str | None = None
    buf: list[str] = []
    header = ''
    seen: set[str] = set()

    def emit():
        if acc is None:
            return None
        if acc in seen:
            raise EtlError(f'duplicate accession {acc}')
        seen.add(acc)
        gn = re.search(r'\bGN=(\S+)', header)
        name = re.match(r'sp\|[^|]+\|\S+\s+(.*?)\s+OS=', header)
        return acc, ''.join(buf), gn.group(1) if gn else None, name.group(1) if name else None

    with gzip.open(path, 'rt') as fh:
        for line in fh:
            if line.startswith('>'):
                rec = emit()
                if rec:
                    yield rec
                header = line[1:].strip()
                parts = header.split('|')
                acc = parts[1] if len(parts) >= 3 else None
                buf = []
            else:
                buf.append(line.strip())
    rec = emit()
    if rec:
        yield rec


def step_protein(conn: Connection, fasta: Path, source_id: str, release: str, report: Report) -> dict[str, str]:
    seqs: dict[str, str] = {}
    rows = []
    for acc, seq, gene, name in read_fasta(fasta):
        seqs[acc] = seq
        rows.append({'uniprot_acc': acc, 'gene_symbol': gene, 'protein_name': name, 'length': len(seq),
                     'sequence': seq, 'uniprot_release': release, 'source_id': source_id})
    cols = ['gene_symbol', 'protein_name', 'length', 'sequence', 'uniprot_release', 'source_id']
    c: Counter = Counter()
    for i in range(0, len(rows), 2000):
        c.update(sync(conn, T['protein'], ['uniprot_acc'], rows[i:i + 2000], cols))
    report.add('protein', c)
    return seqs


# ------------------------------------------------------------------ steps 3-4: tile and screen
def read_screen(path: Path) -> dict[tuple[str, int], tuple[str, float | None, float | None]]:
    out: dict[tuple[str, int], tuple[str, float | None, float | None]] = {}
    with path.open(encoding='utf-8') as fh:
        next(fh)
        for line in fh:
            pep, reads, psi = line.rstrip('\n').split('\t')
            head, _, n = pep.rpartition('_')
            acc = head.split('_', 1)[0]
            try:
                n_i = int(n)
            except ValueError:
                continue
            r = None if reads in ('NA', '') else float(reads)
            p = None if psi in ('NA', '') else float(psi)
            out[(acc, n_i)] = (pep, r, p)
    return out


def tier1_status(psi: float | None, reads: float | None, read_min: float, gate: R3Gate) -> str:
    """R3 tier 1: the screen PSI goes through the frozen logistic (DEVIATIONS.md §7). It is never compared with the
    4.0 of the intrinsic PSI(WT) scale: the two scales differ by about 0.9 and that rule had specificity 0.20."""
    if psi is None or reads is None or reads < read_min:
        return 'measured_unreliable'
    return gate.tier1_status(psi)


def step_tiles(conn: Connection, seqs: dict[str, str], screen: dict, uniprot_source: str, params: dict,
               report: Report, gate: R3Gate) -> None:
    L, step = params['tile']['length'], params['tile']['step']
    rm = params['screen']['read_min']
    matched: set[tuple[str, int]] = set()
    counts: Counter = Counter()
    sync_c: Counter = Counter()
    accs = sorted(seqs)
    cols = ['start_pos', 'end_pos', 'sequence', 'scorable', 'screen_peptide_id', 'psi_wt_measured',
            'reads_measured', 'psi_wt_predicted', 'psi_wt_predicted_by', 'domain_status', 'source_id']
    for i in range(0, len(accs), 1500):
        rows = []
        for acc in accs[i:i + 1500]:
            seq = seqs[acc]
            for n in range(1, n_tiles(len(seq)) + 1):
                start = (n - 1) * step + 1
                ts = seq[start - 1:start - 1 + L]
                ok = is_scorable(ts)
                pep, reads, psi = screen.get((acc, n), (None, None, None))
                status = 'unknown'
                if pep is not None:
                    matched.add((acc, n))
                    if ok:
                        status = tier1_status(psi, reads, rm, gate)
                    else:
                        counts['screen_matched_not_scorable'] += 1
                rows.append({'uniprot_acc': acc, 'tile_index': n, 'start_pos': start, 'end_pos': start + L - 1,
                             'sequence': ts, 'scorable': ok, 'screen_peptide_id': pep,
                             'psi_wt_measured': psi if pep is not None else None,
                             'reads_measured': reads if pep is not None else None,
                             'psi_wt_predicted': None, 'psi_wt_predicted_by': None,
                             'domain_status': status, 'source_id': uniprot_source})
        # R3 tier 2 for scorable tiles the screen did not measure, once per chunk: stored so the tile picker and a
        # prediction always show the same status (FR-09)
        todo = [r for r in rows if r['scorable'] and r['domain_status'] == 'unknown'] if gate.usable_tier2 else []
        for r, (st, x_hat) in zip(todo, gate.assess_many([r['sequence'] for r in todo]), strict=True):
            r.update(domain_status=st, psi_wt_predicted=x_hat, psi_wt_predicted_by=gate.gate_model_id)
        for r in rows:
            if r['scorable']:
                counts[r['domain_status']] += 1
        sync_c.update(sync(conn, T['tile'], ['uniprot_acc', 'tile_index'], rows, cols))
    report.add('tile', sync_c)
    unmatched = [k for k in screen if k not in matched]
    reasons: Counter = Counter()
    for acc, n in unmatched:
        if acc not in seqs:
            reasons['accession_not_in_snapshot'] += 1
        else:
            reasons['tile_index_beyond_last_window'] += 1
            excess = n - n_tiles(len(seqs[acc]))
            reasons['beyond_last_window_by_1' if excess == 1 else 'beyond_last_window_by_2' if excess == 2
                    else 'beyond_last_window_by_3_or_more'] += 1
    report.notes['tiles_per_domain_status'] = {k: int(v) for k, v in counts.items() if k != 'screen_matched_not_scorable'}
    report.notes['screen_rows'] = len(screen)
    report.notes['screen_rows_unmatched'] = len(unmatched)
    report.notes['screen_rows_unmatched_reasons'] = dict(reasons)
    report.notes['screen_matched_not_scorable'] = int(counts['screen_matched_not_scorable'])


# ------------------------------------------------------------------ step 5: measured cells
def step_measured(conn: Connection, npz: Path, seqs: dict[str, str], source_id: str, report: Report) -> None:
    z = np.load(npz, allow_pickle=False)
    X, y, idx, peps = z['X'], z['y'], z['idx'], z['peps']
    tile_ids = {(r.uniprot_acc, r.tile_index): (r.tile_id, r.sequence) for r in conn.execute(
        select(T['tile'].c.uniprot_acc, T['tile'].c.tile_index, T['tile'].c.tile_id, T['tile'].c.sequence))}
    rows: list[dict] = []
    mismatches = 0
    for pep, (a, b) in zip(peps, idx, strict=False):
        acc, n = str(pep).split('_')[0], int(str(pep).split('_')[-1])
        key = (acc, n)
        if key not in tile_ids:
            mismatches += int(b - a)
            continue
        tile_id, tseq = tile_ids[key]
        Xall, cells = feature_matrix(tseq)
        j = 0
        for r in range(int(a), int(b)):
            while j < len(cells) and np.abs(Xall[j] - X[r, :180]).max() > 1e-9:
                j += 1
            if j == len(cells):                    # row not found in order: tile sequence or order disagrees
                mismatches += 1
                j = 0
                continue
            pos, aa = cells[j]
            rows.append({'tile_id': tile_id, 'position': pos, 'mut_aa': aa, 'delta_psi': float(y[r]),
                         'in_training_set': True, 'source_id': source_id})
            j += 1
    if mismatches:
        raise EtlError(f'ETL-04: {mismatches} training cells do not match the UniProt-derived tile features')
    c: Counter = Counter()
    for i in range(0, len(rows), 20000):
        c.update(sync(conn, T['measured_cell'], ['tile_id', 'position', 'mut_aa'], rows[i:i + 20000],
                      ['delta_psi', 'in_training_set', 'source_id']))
    report.add('measured_cell', c)
    report.notes['training_peptides'] = int(len(peps))
    report.notes['training_cells'] = len(rows)
    report.notes['training_tile_mismatches'] = mismatches


# ------------------------------------------------------------------ step 6: ClinVar
PCHANGE = re.compile(r'\(p\.([A-Z][a-z]{2})(\d+)([A-Z][a-z]{2})\)')
THREE = {'Ala': 'A', 'Arg': 'R', 'Asn': 'N', 'Asp': 'D', 'Cys': 'C', 'Gln': 'Q', 'Glu': 'E', 'Gly': 'G',
         'His': 'H', 'Ile': 'I', 'Leu': 'L', 'Lys': 'K', 'Met': 'M', 'Phe': 'F', 'Pro': 'P', 'Ser': 'S',
         'Thr': 'T', 'Trp': 'W', 'Tyr': 'Y', 'Val': 'V'}


def clinsig_class(text_: str) -> str:
    t = text_.lower()
    if 'conflicting' in t:
        return 'conflicting'
    if 'pathogenic' in t:
        return 'pathogenic' if re.search(r'(?<!likely )pathogenic', t) else 'likely_pathogenic'
    if 'uncertain' in t:
        return 'vus'
    if 'benign' in t:
        return 'benign' if re.search(r'(?<!likely )benign', t) else 'likely_benign'
    return 'other'


def parse_eval_date(s: str) -> date | None:
    for fmt in ('%b %d, %Y', '%Y-%m-%d'):
        try:
            return datetime.strptime(s.strip(), fmt).date()
        except ValueError:
            continue
    return None


def stream_clinvar(path: Path) -> Iterator[dict]:
    seen: set[str] = set()
    with gzip.open(path, 'rt', errors='replace') as fh:
        header = fh.readline().lstrip('#').rstrip('\n').split('\t')
        col = {n: i for i, n in enumerate(header)}
        need = ('Name', 'GeneSymbol', 'ClinicalSignificance', 'VariationID')
        miss = [n for n in need if n not in col]
        if miss:
            raise EtlError(f'ClinVar file lacks columns {miss}')
        rs, le = col.get('ReviewStatus'), col.get('LastEvaluated')
        for line in fh:
            f = line.rstrip('\n').split('\t')
            if len(f) <= col['Name']:
                continue
            vid = f[col['VariationID']]
            if vid in seen:
                continue
            m = PCHANGE.search(f[col['Name']])
            if not m:
                continue
            ref, alt = THREE.get(m.group(1)), THREE.get(m.group(3))
            if not ref or not alt or ref == alt:
                continue
            seen.add(vid)
            yield {'variation_id': int(vid), 'gene': f[col['GeneSymbol']].split(';')[0].split('|')[0].strip(),
                   'pos': int(m.group(2)), 'ref': ref, 'alt': alt, 'clinsig': clinsig_class(f[col['ClinicalSignificance']]),
                   'review_status': (f[rs].strip() or None) if rs is not None and len(f) > rs else None,
                   'last_evaluated': parse_eval_date(f[le]) if le is not None and len(f) > le else None}


def active_clinvar_snapshot(conn: Connection) -> dict | None:
    cs = T['clinvar_snapshot']
    row = conn.execute(select(cs).where(cs.c.state == 'active')).mappings().first()
    return dict(row) if row else None


def clinvar_difference(conn: Connection, old_id: str, new_id: str) -> dict:
    """What changed between two loaded snapshots, counted over the variants they hold (plan-system 3.2, DATA-05).

    Both snapshots are loaded with the same `--clinvar-scope`, so "the variants they hold" is the tile region the
    scope describes. Three numbers, as the plan asks for: added, removed, reclassified.
    """
    cv = T['clinvar_variant']
    cols = (cv.c.variation_id, cv.c.uniprot_acc, cv.c.protein_pos, cv.c.ref_aa, cv.c.alt_aa, cv.c.clinsig)
    old = {r.variation_id: r for r in conn.execute(select(*cols).where(cv.c.snapshot_id == old_id))}
    new = {r.variation_id: r for r in conn.execute(select(*cols).where(cv.c.snapshot_id == new_id))}
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    reclassified = [vid for vid in sorted(set(old) & set(new)) if old[vid].clinsig != new[vid].clinsig]

    def sample(vids: list[int], side: dict) -> list[dict]:
        return [{'variation_id': v, 'uniprot_acc': side[v].uniprot_acc, 'protein_pos': side[v].protein_pos,
                 'ref_aa': side[v].ref_aa, 'alt_aa': side[v].alt_aa, 'clinsig': side[v].clinsig,
                 **({'clinsig_before': old[v].clinsig} if v in old and v in new else {})}
                for v in vids[:20]]

    return {
        'counts': {'old_total': len(old), 'new_total': len(new), 'added': len(added), 'removed': len(removed),
                   'reclassified': len(reclassified), 'unchanged': len(set(old) & set(new)) - len(reclassified)},
        'added': sample(added, new),
        'removed': sample(removed, old),
        'reclassified': sample(reclassified, new),
        'truncated': {k: max(0, n - 20) for k, n in
                      (('added', len(added)), ('removed', len(removed)), ('reclassified', len(reclassified)))},
    }


def step_clinvar(conn: Connection, path: Path, seqs: dict[str, str], genes: dict[str, str | None], source_id: str,
                 file_date: date, scope: str, report: Report, *, activate: bool = True) -> None:
    gene2acc: dict[str, list[str]] = {}
    for acc, g in genes.items():
        if g:
            gene2acc.setdefault(g, []).append(acc)
    in_domain: set[tuple[str, int]] = set()
    if scope == 'degron-only':
        t = T['tile']
        in_domain = {(r.uniprot_acc, r.tile_index) for r in conn.execute(
            select(t.c.uniprot_acc, t.c.tile_index).where(t.c.domain_status == 'measured_in_domain'))}
    cols = ['uniprot_acc', 'protein_pos', 'ref_aa', 'alt_aa', 'clinsig', 'review_status', 'last_evaluated',
            'clinvar_file_date', 'source_id']
    stats: Counter = Counter()
    seen_ids: set[int] = set()
    batch: list[dict] = []
    sync_c: Counter = Counter()

    # plan-system 3.2: this load is its own snapshot. The one in use is left exactly as it is, so an instance keeps
    # answering from it while the new file is read and compared.
    previous = active_clinvar_snapshot(conn)
    same = conn.execute(select(T['clinvar_snapshot'].c.snapshot_id).where(
        T['clinvar_snapshot'].c.clinvar_file_date == file_date,
        T['clinvar_snapshot'].c.scope == scope)).scalars().first()
    snapshot_id = str(same) if same else str(uuid.uuid4())
    if not same:
        conn.execute(insert(T['clinvar_snapshot']).values(
            snapshot_id=snapshot_id, clinvar_file_date=file_date, source_id=source_id, scope=scope,
            state='available', loaded_at=datetime.now(UTC), variant_count=0, notes=None))
    # When the same file and scope were loaded before, that snapshot is refreshed in place: `sync` leaves an equal
    # row untouched, so running the ETL twice changes nothing (ETL-02). Its `state` is not touched here either —
    # re-loading the file a user is already serving must not quietly take it out of use.

    def flush():
        nonlocal batch
        if batch:
            sync_c.update(sync(conn, T['clinvar_variant'], ['snapshot_id', 'variation_id'], batch, cols))
            batch = []

    for v in stream_clinvar(path):
        stats['missense_read'] += 1
        accs = gene2acc.get(v['gene'])
        if not accs:
            stats['gene_not_in_snapshot'] += 1
            continue
        hit = None
        for acc in sorted(accs):
            s = seqs[acc]
            if v['pos'] <= len(s) and s[v['pos'] - 1] == v['ref']:
                hit = acc
                break
        if hit is None:
            stats['reference_residue_mismatch'] += 1
            continue
        nmax = n_tiles(len(seqs[hit]))
        if scope in ('in-tiles', 'degron-only'):
            if nmax == 0 or v['pos'] > (nmax - 1) * 23 + 28:
                stats['outside_all_tiles'] += 1
                continue
        if scope == 'degron-only':
            n_hi = (v['pos'] - 1) // 23 + 1
            if not any((hit, n) in in_domain for n in (n_hi - 1, n_hi) if n >= 1):
                stats['outside_in_domain_tiles'] += 1
                continue
        seen_ids.add(v['variation_id'])
        batch.append({'snapshot_id': snapshot_id, 'variation_id': v['variation_id'], 'uniprot_acc': hit,
                      'protein_pos': v['pos'],
                      'ref_aa': v['ref'], 'alt_aa': v['alt'], 'clinsig': v['clinsig'],
                      'review_status': v['review_status'], 'last_evaluated': v['last_evaluated'],
                      'clinvar_file_date': file_date, 'source_id': source_id})
        if len(batch) >= 20000:
            flush()
    flush()
    cvt = T['clinvar_variant']
    existing = {r[0] for r in conn.execute(select(cvt.c.variation_id).where(cvt.c.snapshot_id == snapshot_id))}
    stale = sorted(existing - seen_ids)                       # only inside this snapshot; the active one is untouched
    for i in range(0, len(stale), 5000):
        conn.execute(delete(cvt).where(cvt.c.snapshot_id == snapshot_id,
                                       cvt.c.variation_id.in_(stale[i:i + 5000])))
    sync_c['deleted'] += len(stale)
    report.add('clinvar_variant', sync_c)
    stats['loaded'] = len(seen_ids)

    cs = T['clinvar_snapshot']
    conn.execute(update(cs).where(cs.c.snapshot_id == snapshot_id).values(
        variant_count=len(seen_ids), notes={k: int(v) for k, v in stats.items()}))

    note: dict = {'scope': scope, 'snapshot_id': snapshot_id, 'file_date': file_date.isoformat(),
                  **{k: int(v) for k, v in stats.items()}}
    if previous and previous['snapshot_id'] != snapshot_id:
        note['difference_from_active'] = clinvar_difference(conn, previous['snapshot_id'], snapshot_id)['counts']
        note['previous_file_date'] = previous['clinvar_file_date'].isoformat() \
            if hasattr(previous['clinvar_file_date'], 'isoformat') else str(previous['clinvar_file_date'])
    if activate or previous is None:
        # The first snapshot of an empty instance has to answer requests, or nothing would be annotated at all.
        conn.execute(update(cs).values(state='available'))
        conn.execute(update(cs).where(cs.c.snapshot_id == snapshot_id).values(state='active'))
        note['activated'] = True
    else:
        note['activated'] = False
        note['activate_with'] = 'python -m etl.load --clinvar-activate ' + snapshot_id
    report.notes['clinvar'] = note


# ------------------------------------------------------------------ step 6b: uniprot_feature (plan-system 2.4)
FEATURE_KINDS = ('Modified residue', 'Cross-link', 'Region', 'Motif', 'Domain', 'Compositional bias')


def gff_unescape(s: str) -> str:
    """Undo the percent-encoding GFF3 requires in attribute values (`%3B` for ';', `%3D` for '=', and so on)."""
    return unquote(s)


def read_gff_features(path: Path, kinds: Iterable[str], stats: Counter | None = None) -> Iterator[dict]:
    """Yield the features of the wanted types from a UniProt GFF3 file.

    Only the columns UniProt fills are read: accession, type, start, end and the `Note`/`evidence` attributes.
    Lines of another type, and the rare line whose coordinates are not positive integers, are counted in `stats`
    and dropped — never guessed at.
    """
    wanted = set(kinds)
    tally: Counter = stats if stats is not None else Counter()
    with gzip.open(path, 'rt', errors='replace') as fh:
        for line in fh:
            if line.startswith('#'):
                continue
            f = line.rstrip('\n').split('\t')
            if len(f) < 9:
                tally['feature_unparsable'] += 1
                continue
            if f[2] not in wanted:
                tally['feature_skipped_kind'] += 1
                continue
            try:
                start, end = int(f[3]), int(f[4])
            except ValueError:
                tally['feature_unparsable'] += 1
                continue
            if start < 1 or end < start:
                tally['feature_unparsable'] += 1
                continue
            attrs: dict[str, str] = {}
            for part in f[8].split(';'):
                k, _, v = part.partition('=')
                if k:
                    attrs[k.strip()] = gff_unescape(v)
            tally['feature_of_wanted_kind'] += 1
            yield {'uniprot_acc': f[0], 'kind': f[2], 'start_pos': start, 'end_pos': end,
                   'note': attrs.get('Note') or None, 'evidence': attrs.get('evidence') or None}


def active_feature_snapshot(conn: Connection) -> dict | None:
    fs = T['feature_snapshot']
    row = conn.execute(select(fs).where(fs.c.state == 'active')).mappings().first()
    return dict(row) if row else None


def step_uniprot_features(conn: Connection, gff: Path, feature_fasta: Path, seqs: dict[str, str], source_id: str,
                          feature_release: str, reference_release: str, report: Report, *,
                          kinds: Iterable[str] = FEATURE_KINDS, activate: bool = True) -> None:
    """Load the curated UniProt features of the reference proteins (plan-system 2.4).

    The feature file and the sequences this service serves need not be the same UniProt release (23 Nov 2026:
    features 2026_04, sequences 2026_03), and a feature coordinate is only meaningful against the sequence it was
    curated on. So the FASTA of the *feature* release is read here and compared, protein by protein, with the
    sequence already loaded: features are kept **only** where the two are byte-for-byte identical, and every other
    protein is reported as not loaded. No coordinate is ever shifted, trimmed to fit or realigned — a changed
    sequence gives no features rather than features in the wrong place.

    Like ClinVar (3.2), a load is its own snapshot: a newer release lands beside the one in use.
    """
    kinds = tuple(kinds)
    feature_seqs = {acc: seq for acc, seq, _, _ in read_fasta(feature_fasta)}
    comparable = {acc for acc, seq in seqs.items() if feature_seqs.get(acc) == seq}
    stats: Counter = Counter()
    stats['protein_in_reference'] = len(seqs)
    stats['protein_in_feature_file'] = len(feature_seqs)
    stats['protein_comparable'] = len(comparable)
    excluded = {acc: ('sequence_changed' if acc in feature_seqs else 'absent_from_feature_release')
                for acc in seqs if acc not in comparable}
    stats['protein_sequence_changed'] = sum(1 for r in excluded.values() if r == 'sequence_changed')
    stats['protein_absent_from_feature_file'] = sum(
        1 for r in excluded.values() if r == 'absent_from_feature_release')

    previous = active_feature_snapshot(conn)
    fs = T['feature_snapshot']
    same = conn.execute(select(fs.c.snapshot_id).where(
        fs.c.feature_release == feature_release,
        fs.c.reference_release == reference_release)).scalars().first()
    snapshot_id = str(same) if same else str(uuid.uuid4())
    if not same:
        conn.execute(insert(fs).values(
            snapshot_id=snapshot_id, source_id=source_id, feature_release=feature_release,
            reference_release=reference_release, kinds=list(kinds), state='available', loaded_at=datetime.now(UTC),
            feature_count=0, protein_comparable=0, protein_not_comparable=0, notes=None))
    # Loading the same release twice refreshes that snapshot in place; `sync` leaves an equal row untouched, so the
    # second run reports no change (ETL-02). Its `state` is not touched: re-reading the file an instance is serving
    # must not quietly take it out of use.

    per_protein: dict[str, list[dict]] = {}
    for f in read_gff_features(gff, kinds, stats):
        acc = f['uniprot_acc']
        if acc not in seqs:
            stats['feature_protein_not_in_reference'] += 1
            continue
        if acc not in comparable:
            stats['feature_protein_sequence_not_comparable'] += 1
            continue
        if f['end_pos'] > len(seqs[acc]):
            # It happens even when the two sequences are identical: UniProt positions a few features on an isoform
            # rather than on the canonical sequence (41 of 163 481 on 23 Nov 2026, mostly phosphosites). The
            # position means nothing on the sequence served here, so the feature is dropped and counted, never
            # clamped to the last residue.
            stats['feature_outside_sequence'] += 1
            continue
        per_protein.setdefault(acc, []).append(f)

    cols = ['kind', 'start_pos', 'end_pos', 'note', 'evidence', 'source_id']
    rows: list[dict] = []
    for acc in sorted(per_protein):
        ordered = sorted(per_protein[acc], key=lambda f: (f['kind'], f['start_pos'], f['end_pos'], f['note'] or '',
                                                          f['evidence'] or ''))
        for i, f in enumerate(ordered, start=1):
            rows.append({'snapshot_id': snapshot_id, 'uniprot_acc': acc, 'feature_index': i, 'kind': f['kind'],
                         'start_pos': f['start_pos'], 'end_pos': f['end_pos'], 'note': f['note'],
                         'evidence': f['evidence'], 'source_id': source_id})
    stats['loaded'] = len(rows)
    sync_c: Counter = Counter()
    for i in range(0, len(rows), 20000):
        sync_c.update(sync(conn, T['uniprot_feature'], ['snapshot_id', 'uniprot_acc', 'feature_index'],
                           rows[i:i + 20000], cols))

    uf = T['uniprot_feature']
    keys = {(r['uniprot_acc'], r['feature_index']) for r in rows}
    stale = [(a, i) for a, i in conn.execute(
        select(uf.c.uniprot_acc, uf.c.feature_index).where(uf.c.snapshot_id == snapshot_id))
        if (a, i) not in keys]
    for acc, idx in stale:
        conn.execute(delete(uf).where(uf.c.snapshot_id == snapshot_id, uf.c.uniprot_acc == acc,
                                      uf.c.feature_index == idx))
    sync_c['deleted'] += len(stale)
    report.add('uniprot_feature', sync_c)

    # Which proteins were skipped, and why: the interface must be able to say "not comparable" rather than
    # "no features" for them (FR-65).
    fpe = T['feature_protein_excluded']
    ex_rows = [{'snapshot_id': snapshot_id, 'uniprot_acc': acc, 'reason': reason}
               for acc, reason in sorted(excluded.items())]
    ex_c = sync(conn, fpe, ['snapshot_id', 'uniprot_acc'], ex_rows, ['reason'])
    keep = set(excluded)
    gone = [a for a in conn.execute(select(fpe.c.uniprot_acc).where(fpe.c.snapshot_id == snapshot_id)).scalars()
            if a not in keep]
    for acc in gone:
        conn.execute(delete(fpe).where(fpe.c.snapshot_id == snapshot_id, fpe.c.uniprot_acc == acc))
    ex_c['deleted'] += len(gone)
    report.add('feature_protein_excluded', ex_c)

    conn.execute(update(fs).where(fs.c.snapshot_id == snapshot_id).values(
        feature_count=len(rows), protein_comparable=len(comparable),
        protein_not_comparable=len(seqs) - len(comparable), kinds=list(kinds),
        notes={k: int(v) for k, v in stats.items()}))

    note: dict = {'snapshot_id': snapshot_id, 'feature_release': feature_release,
                  'reference_release': reference_release, 'kinds': list(kinds),
                  **{k: int(v) for k, v in stats.items()},
                  'coordinate_rule': 'features loaded only where the reference sequence is byte-for-byte identical '
                                     'to the feature release; no coordinate is realigned'}
    if activate or previous is None:
        # The first snapshot of an empty instance has to answer requests, or nothing would be annotated at all.
        conn.execute(update(fs).values(state='available'))
        conn.execute(update(fs).where(fs.c.snapshot_id == snapshot_id).values(state='active'))
        note['activated'] = True
    else:
        note['activated'] = False
        note['activate_with'] = 'python -m etl.load --features-activate ' + snapshot_id
    report.notes['uniprot_features'] = note


# ------------------------------------------------------------------ step 7: model
def build_model_card(params: dict, res: dict, curve: dict) -> tuple[dict, dict, str]:
    m = params['model']
    pl, raw = res['metrics']['platt'], res['metrics']['raw']
    util = res.get('utility', {}).get('top10pct', {})
    ridge_ext = curve['results']['ridge']['ext']
    metrics = {
        'source_file': 'research/calibration-p6-2026-10-22/results.json',
        'curve_source_file': 'research/learning-curve-2026-10-22/results.json',
        'evidence': 'development out-of-fold benchmark on 91 peptides / 89 clusters; not external validation',
        'auroc_macro_ensemble_ext4.0': ridge_ext['macro_auroc_ensemble'],
        'auroc_macro_per_seed': ridge_ext['macro_auroc_per_seed'],
        'p0_verdict_ridge': curve.get('verdict', {}).get('ridge'),
        'brier_platt': pl['brier'], 'brier_platt_ci95': pl['brier_ci95'],
        'brier_raw': raw['brier'], 'brier_raw_ci95': raw['brier_ci95'],
        'ece_platt': pl['ece'], 'bss_vs_base_rate_platt': pl['bss_vs_const'],
        'enrichment_top10pct': util.get('enrichment'), 'precision_top10pct': util.get('precision'),
        'n_test_cells': res['n_test_cells'], 'n_test_peptides': res['n_test_peptides'],
        'n_test_clusters': res['n_test_clusters'], 'seeds': res['seeds'],
    }
    calibration = {
        'method': 'platt (default), isotonic available', 'mean_predicted_probability_platt': pl['mean_pred'],
        'recalibration_line_platt': pl['recalibration_line'],
        'note': 'Probabilities are for the event DeltaPSI >= 1.0 in the training domain; they run about 13 % low on '
                'the original 91-peptide domain.',
    }
    ci = metrics['brier_platt_ci95']
    card = f"""# Model card: {m['model_id']}

**What it predicts.** For each of the 532 single substitutions of a 28-residue internal tile, the calibrated
probability of the event `DeltaPSI >= 1.0` (the substitution stabilises the GFP reporter by at least one PSI unit)
in the GPS assay of Zhang et al. 2023.

**Model.** Ridge regression on 180 features (wild-type and mutant one-hot, tile composition, one-hot context at
offsets -3..+3), trained on 176 peptides / 92,337 cells (wild-type PSI <= 4.0), with Platt calibration.

**Evidence ({metrics['evidence']}).**
Macro AUROC {metrics['auroc_macro_ensemble_ext4.0']:.4f} (three seeds, ensemble).
Platt Brier {metrics['brier_platt']:.4f} (95 % CI {ci[0]:.4f} to {ci[1]:.4f}) against {metrics['brier_raw']:.4f} for the raw score.
Top 10 % of substitutions per tile enrich positives about {metrics['enrichment_top10pct']['mean']:.1f}-fold over random.
The 176 training peptides include those used for the numbers above only in cross-fitted folds; **the
interface's measured-data overlay is training data, not validation.**

**Limits.** Valid for 28-mer tiles of the GPS assay and tiles with wild-type PSI <= 4.0. A tile outside this domain,
or of unknown domain, is not covered. Probabilities are not probabilities of disease. No external validation exists.
"""
    return metrics, calibration, card


def step_gate(conn: Connection, paths: dict[str, Path], params: dict, model_dir: Path, report: Report) -> R3Gate:
    """Copy the frozen R3 gate next to the effect model, write the application's own card for it (the R3 files are
    not edited) and register it as the default `gate` model."""
    g = params['gate']
    model_dir.mkdir(parents=True, exist_ok=True)
    target = model_dir / g['weights_file']
    if not target.exists() or sha256_file(target) != sha256_file(paths['gate_weights']):
        shutil.copyfile(paths['gate_weights'], target)
    source_card = json.loads(paths['gate_card'].read_text(encoding='utf-8'))
    card = card_for(target, g['gate_model_id'], source_card)
    (model_dir / GATE_CARD).write_text(json.dumps(card, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    gate = R3Gate(target, card)
    cuts = gate.cuts()
    frozen = datetime.fromisoformat(g['frozen_at'])
    md = (f"# Domain gate {g['gate_model_id']}\n\nFrozen output of experiment R3 "
          f"(research/r3-domain-gate-2026-10-22). Tier 1 maps the screen PSI x through "
          f"P = σ({gate.m1[0]:.3f} {gate.m1[1]:+.3f}·x): in-domain for x ≤ {cuts['tier1']['in_at_or_below']:.3f}, "
          f"out for x ≥ {cuts['tier1']['out_at_or_above']:.3f}, borderline between. Tier 2 predicts the screen PSI "
          f"from 420 sequence counts and maps it through P = σ({gate.m2[0]:.3f} {gate.m2[1]:+.3f}·x̂) "
          f"(cuts {cuts['tier2']['in_at_or_below']:.3f} / {cuts['tier2']['out_at_or_above']:.3f}).\n\n"
          "**Limits.** The gate says how much a tile resembles the training domain; it says nothing about the "
          "accuracy of ΔPSI scores there. Development OOF evaluation only (R3 AUROC tier 1 "
          f"{source_card['tier1']['auroc_oof']:.3f}, tier 2 {source_card['tier2']['auroc_oof']:.3f}).\n")
    row = {'model_id': g['gate_model_id'], 'role': 'gate', 'kind': card['kind'], 'status': 'frozen',
           'is_default': True, 'tile_length': 28, 'feature_spec': '20 aa counts + 400 adjacent-pair counts',
           'weights_path': g['weights_file'], 'weights_sha256': card['weights_sha256'],
           'event_definition': 'P(intrinsic PSI(WT) <= 4.0)',
           'domain_description': 'in-domain P >= 0.8, borderline 0.5 <= P < 0.8, out-of-domain P < 0.5',
           'metrics': {'tier1': source_card['tier1'], 'tier2': source_card['tier2'], 'cuts': cuts},
           'calibration': None, 'trained_on_sources': ['zhang2023-geo-gse240610', 'zhang2023-mendeley-v2'],
           'evidence_label': 'development OOF benchmark, not external validation', 'card_markdown': md,
           'created_at': frozen, 'frozen_at': frozen}
    cols = ['role', 'kind', 'status', 'is_default', 'tile_length', 'feature_spec', 'weights_path', 'weights_sha256',
            'event_definition', 'domain_description', 'metrics', 'calibration', 'trained_on_sources',
            'evidence_label', 'card_markdown', 'frozen_at']
    report.add('model_version', sync(conn, T['model_version'], ['model_id'], [row], cols))
    report.notes['gate_weights_sha256'] = card['weights_sha256']
    report.notes['gate_cuts'] = cuts
    return gate


def step_model(conn: Connection, paths: dict[str, Path], params: dict, model_dir: Path, report: Report) -> None:
    m = params['model']
    model_dir.mkdir(parents=True, exist_ok=True)
    target = model_dir / m['weights_file']
    src = paths['model_weights']
    if not target.exists() or sha256_file(target) != sha256_file(src):
        shutil.copyfile(src, target)
    sha = sha256_file(target)
    res = json.loads(paths['model_results'].read_text(encoding='utf-8'))
    curve = json.loads(paths['curve_results'].read_text(encoding='utf-8'))
    metrics, calibration, card = build_model_card(params, res, curve)
    frozen = datetime.fromisoformat(m['frozen_at'])
    row = {
        'model_id': m['model_id'], 'role': 'effect', 'kind': 'ridge_platt', 'status': 'frozen', 'is_default': True,
        'tile_length': 28, 'feature_spec': m['feature_spec'], 'weights_path': m['weights_file'],
        'weights_sha256': sha, 'event_definition': m['event_definition'],
        'domain_description': m['domain_description'], 'metrics': metrics, 'calibration': calibration,
        'trained_on_sources': ['zhang2023-mendeley-v2'],
        'evidence_label': 'development OOF benchmark, not external validation', 'card_markdown': card,
        'created_at': frozen, 'frozen_at': frozen}
    cols = ['role', 'kind', 'status', 'is_default', 'tile_length', 'feature_spec', 'weights_path', 'weights_sha256',
            'event_definition', 'domain_description', 'metrics', 'calibration', 'trained_on_sources',
            'evidence_label', 'card_markdown', 'frozen_at']
    report.add('model_version', sync(conn, T['model_version'], ['model_id'], [row], cols))
    report.notes['model_weights_sha256'] = sha


def lora_card(manifest: dict) -> str:
    ev = manifest['evaluation']
    c = ev['contrasts']
    vs_frozen = c['esm2_35m-lora-D_minus_esm2_35m-frozen-D']
    vs_w5 = c['esm2_35m-lora-D_minus_ordered-w5-D']
    gt5 = ev['gt5_peptide_macro_mae']
    return f"""# Model card: {manifest['model_id']}

**What it predicts.** For each of the 532 single substitutions of a 28-residue tile, a raw DeltaPSI score and the
calibrated probability of the event `DeltaPSI >= 1.0` in the GPS reporter assay of Zhang et al. 2023.

**Model.** ESM-2 35M ({manifest['base']['repo']} at revision {manifest['base']['revision'][:12]}) with rank-8 LoRA
adapters on the attention query/value projections and a small regression head, refitted on all of W
({manifest['training']['cells']:,} cells, every wild-type PSI); mean of three seeds (17, 29, 43), then a three-class
logistic calibrator fitted on ensemble out-of-fold predictions of W only (no held-out cells).

**Evidence (development, not external validation).** {ev['evaluation']} on {ev['denominators']['peptides']:,}
peptides / {ev['denominators']['groups']} groups: peptide macro MAE {ev['peptide_macro_mae']:.4f}. Paired difference
in macro MAE against frozen-D {vs_frozen['delta']:+.4f} (adjusted CI {vs_frozen['ci_adjusted'][0]:+.4f} to
{vs_frozen['ci_adjusted'][1]:+.4f}) and against W5-D ridge {vs_w5['delta']:+.4f} (adjusted CI
{vs_w5['ci_adjusted'][0]:+.4f} to {vs_w5['ci_adjusted'][1]:+.4f}). In the stratum PSI(WT) > 5 the zero predictor is
better (MAE {gt5['zero']:.4f} against {gt5['esm2_35m-lora-D']:.4f}). The held-out source had been examined before.

**Limits.** {manifest['claim_boundary']} Status `{manifest['scientific_status']}`; serving promotion
`{manifest['serving_promotion']}`. Scoring a tile on the CPU takes seconds (1,599 forward passes of a 35M network), not
milliseconds. Probabilities are not probabilities of disease.
"""


def step_lora(conn: Connection, paths: dict[str, Path], params: dict, model_dir: Path, report: Report) -> None:
    """Optional LoRA-D bundle: verify every file the manifest pins, copy it next to the npz model, register it as a
    frozen, non-default effect model (plan 2.12). PyTorch is not needed here; the API checks it when it loads."""
    cfg = params['lora']
    src_manifest = paths['lora_manifest']
    manifest = json.loads(src_manifest.read_text(encoding='utf-8'))
    if manifest.get('kind') != 'torch_lora' or manifest.get('model_id') != cfg['model_id']:
        raise EtlError('LoRA manifest does not describe the configured model')
    src_bundle = src_manifest.parent / manifest['bundle_dir']
    for rel, meta in sorted(manifest['files'].items()):
        f = src_bundle / rel
        if not f.is_file() or f.stat().st_size != meta['bytes'] or sha256_file(f) != meta['sha256']:
            raise HashMismatch(f'LoRA bundle file differs from its manifest: {rel}')
    model_dir.mkdir(parents=True, exist_ok=True)
    dst_bundle = model_dir / manifest['bundle_dir']
    for rel, meta in sorted(manifest['files'].items()):
        d = dst_bundle / rel
        if not d.is_file() or d.stat().st_size != meta['bytes'] or sha256_file(d) != meta['sha256']:
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src_bundle / rel, d)
    target = model_dir / cfg['manifest_file']
    if not target.exists() or sha256_file(target) != sha256_file(src_manifest):
        shutil.copyfile(src_manifest, target)
    sha = sha256_file(target)
    frozen = datetime.fromisoformat(cfg['frozen_at'])
    ev = manifest['evaluation']
    row = {
        'model_id': cfg['model_id'], 'role': 'effect', 'kind': 'torch_lora', 'status': 'frozen', 'is_default': False,
        'tile_length': 28, 'feature_spec': manifest['features'], 'weights_path': cfg['manifest_file'],
        'weights_sha256': sha, 'event_definition': manifest['event_definition'],
        'domain_description': cfg['domain_description'], 'metrics': ev,
        'calibration': {'method': 'three-class multinomial logistic on the ensemble raw score (request value "platt")',
                        'fit': manifest['calibrator']['fit'], 'train_cells': manifest['calibrator']['train_cells'],
                        'T_fit_cells': manifest['calibrator']['T_fit_cells']},
        'trained_on_sources': ['zhang2023-mendeley-v2', 'own-model-esm2-35m-lora-d-v1'],
        'evidence_label': 'development benchmark (post-hoc transfer, previously examined held-out source), '
                          'not external validation',
        'card_markdown': lora_card(manifest), 'created_at': frozen, 'frozen_at': frozen}
    cols = ['role', 'kind', 'status', 'is_default', 'tile_length', 'feature_spec', 'weights_path', 'weights_sha256',
            'event_definition', 'domain_description', 'metrics', 'calibration', 'trained_on_sources',
            'evidence_label', 'card_markdown', 'frozen_at']
    report.add('model_version', sync(conn, T['model_version'], ['model_id'], [row], cols))
    report.notes['lora_manifest_sha256'] = sha


def lora_wanted(mode: str, sources: dict, topic: Path) -> bool:
    if mode == 'no':
        return False
    if mode == 'yes':
        return True
    _, f = file_of(sources, 'lora_manifest')
    return (topic / 'data' / f['path']).is_file()


def optional_role_wanted(mode: str, role: str, sources: dict, topic: Path) -> bool:
    """Whether an optional role is loaded: `no` never, `yes` always (a missing file then aborts the run at the
    gate), `auto` when the source registers the role and its file is on disk."""
    if mode == 'no':
        return False
    try:
        _, f = file_of(sources, role)
    except EtlError:
        if mode == 'yes':
            raise
        return False
    return True if mode == 'yes' else (topic / 'data' / f['path']).is_file()


# ------------------------------------------------------------------ driver
def run(db_url: str, data_dir_topic: Path | None = None, sources_path: Path | None = None,
        params_path: Path | None = None, clinvar_scope: str = 'in-tiles', model_dir: Path | None = None,
        engine=None, lora: str = 'auto', clinvar_activate: bool = True, features: str = 'auto',
        features_activate: bool = True) -> dict:
    topic = data_dir_topic or find_topic()
    sources, params = load_config(sources_path or HERE / 'sources.yaml', params_path or HERE / 'params.yaml')
    model_dir = model_dir or APP_DIR / 'backend' / 'models'
    engine = engine or make_engine(db_url)
    if clinvar_scope not in ('all', 'in-tiles', 'degron-only', 'none'):
        raise EtlError(f'unknown --clinvar-scope {clinvar_scope!r}')
    if lora not in ('auto', 'yes', 'no'):
        raise EtlError(f'unknown --lora {lora!r}')
    if features not in ('auto', 'yes', 'no'):
        raise EtlError(f'unknown --features {features!r}')
    started = datetime.now(UTC)
    t0 = time.time()
    report = Report()
    with engine.begin() as conn:
        etl_run_id = conn.execute(T['etl_run'].insert().values(
            started_at=started, git_commit=git_commit(topic),
            status='running', report={})).inserted_primary_key[0]
    status = 'failed'
    error: str | None = None
    try:
        roles = ['protein_fasta', 'screen_psi', 'sat_labels', 'model_weights', 'model_results', 'curve_results',
                 'gate_weights', 'gate_card']
        if clinvar_scope != 'none':
            roles.append('clinvar_summary')
        with_lora = 'lora_manifest' in {f['role'] for src in sources.values() for f in src.get('files', [])} \
            and lora_wanted(lora, sources, topic)
        if with_lora:
            roles.append('lora_manifest')
        # plan-system 2.4: the extended annotation layer. `auto` loads it when the registered files are on disk, so
        # an instance without them keeps working exactly as before; `yes` makes a missing file an error.
        with_features = optional_role_wanted(features, 'uniprot_features_gff', sources, topic)
        if with_features:
            roles += ['uniprot_features_gff', 'uniprot_features_fasta']
        # plan-system 2.5: the structure store is files the API reads directly, so the ETL loads no row for it. It
        # still goes through the gate, which is what checks the licence and the manifest hash (R-6, ETL-03).
        if optional_role_wanted('auto', 'structure_manifest', sources, topic):
            roles.append('structure_manifest')
        gate_error: EtlError | None = None
        paths: dict[str, Path] = {}
        with engine.begin() as conn:        # own transaction: the evidence of a failed gate must be kept
            step_sources(conn, sources, report)
            try:
                paths = gate(conn, etl_run_id, sources, topic, roles, report)
            except EtlError as exc:
                gate_error = exc
        if gate_error is not None:
            raise gate_error
        with engine.begin() as conn:
            step_model(conn, paths, params, model_dir, report)
            gate_model = step_gate(conn, paths, params, model_dir, report)
            if with_lora:
                step_lora(conn, paths, params, model_dir, report)
            up_src, _ = file_of(sources, 'protein_fasta')
            geo_src, _ = file_of(sources, 'screen_psi')
            sat_src, _ = file_of(sources, 'sat_labels')
            seqs = step_protein(conn, paths['protein_fasta'], up_src['source_id'], _release(up_src), report)
            genes = {acc: g for acc, _, g, _ in read_fasta(paths['protein_fasta'])}
            screen = read_screen(paths['screen_psi'])
            step_tiles(conn, seqs, screen, up_src['source_id'], params, report, gate_model)
            step_measured(conn, paths['sat_labels'], seqs, sat_src['source_id'], report)
            if with_features:
                feat_src, _ = file_of(sources, 'uniprot_features_gff')
                step_uniprot_features(conn, paths['uniprot_features_gff'], paths['uniprot_features_fasta'], seqs,
                                      feat_src['source_id'], _release(feat_src), _release(up_src), report,
                                      activate=features_activate)
            if clinvar_scope != 'none':
                cv_src, _ = file_of(sources, 'clinvar_summary')
                step_clinvar(conn, paths['clinvar_summary'], seqs, genes, cv_src['source_id'],
                             date.fromisoformat(str(params['clinvar']['file_date'])), clinvar_scope, report,
                             activate=clinvar_activate)
            del geo_src
        status = 'succeeded'
    except Exception as exc:
        error = f'{type(exc).__name__}: {exc}'
        raise
    finally:
        out = {'tables': report.tables, **report.notes, 'seconds': round(time.time() - t0, 1),
               'reference_rows_changed': report.changed(), 'clinvar_scope': clinvar_scope, 'lora': lora,
               'features': features}
        if error:
            out['error'] = error
        with engine.begin() as conn:
            conn.execute(T['etl_run'].update().where(T['etl_run'].c.etl_run_id == etl_run_id).values(
                finished_at=datetime.now(UTC), status=status, report=out))
    return out


def _release(src: dict) -> str:
    m = re.search(r'release (\S+?)[,\s]', src['version'] + ' ')
    return m.group(1) if m else src['version']


def _engine_for(db_url: str):
    from sqlalchemy import create_engine
    return create_engine(db_url, future=True)


def list_clinvar_snapshots(db_url: str) -> dict:
    """The loaded ClinVar snapshots, and for each non-active one its difference from the active one (plan 3.2)."""
    cs = T['clinvar_snapshot']
    with _engine_for(db_url).begin() as conn:
        rows = [dict(r) for r in conn.execute(
            select(cs).order_by(cs.c.clinvar_file_date.desc(), cs.c.loaded_at.desc())).mappings()]
        active = next((r for r in rows if r['state'] == 'active'), None)
        for r in rows:
            if active and r['snapshot_id'] != active['snapshot_id']:
                r['difference_from_active'] = clinvar_difference(conn, active['snapshot_id'], r['snapshot_id'])
    return {'active_snapshot_id': active['snapshot_id'] if active else None, 'snapshots': rows}


def activate_clinvar_snapshot(db_url: str, snapshot_id: str) -> dict:
    """Make a loaded snapshot the one that answers requests. A flag, not a copy.

    Saved analyses are not touched: each carries its own ClinVar overlay in its snapshot (A-6, FR-22). What changes
    is what a **new** analysis sees.
    """
    cs = T['clinvar_snapshot']
    with _engine_for(db_url).begin() as conn:
        row = conn.execute(select(cs).where(cs.c.snapshot_id == snapshot_id)).mappings().first()
        if row is None:
            known = [str(x) for x in conn.execute(select(cs.c.snapshot_id)).scalars()]
            raise EtlError(f'no ClinVar snapshot {snapshot_id!r} is loaded; loaded: {known or "none"}')
        before = active_clinvar_snapshot(conn)
        if before and before['snapshot_id'] == snapshot_id:
            return {'activated': snapshot_id, 'changed': False, 'note': 'this snapshot was already the active one'}
        conn.execute(update(cs).values(state='available'))
        conn.execute(update(cs).where(cs.c.snapshot_id == snapshot_id).values(state='active'))
        out = {'activated': snapshot_id, 'changed': True,
               'file_date': str(row['clinvar_file_date']), 'variant_count': row['variant_count'],
               'previous_snapshot_id': before['snapshot_id'] if before else None,
               'note': 'saved analyses keep the ClinVar overlay stored with them; this changes what a new analysis '
                       'sees (A-6, FR-22)'}
        if before:
            out['difference_from_previous'] = clinvar_difference(conn, before['snapshot_id'], snapshot_id)['counts']
    return out


def list_feature_snapshots(db_url: str) -> dict:
    """The loaded UniProt feature snapshots, newest release first (plan-system 2.4)."""
    fs = T['feature_snapshot']
    with _engine_for(db_url).begin() as conn:
        rows = [dict(r) for r in conn.execute(
            select(fs).order_by(fs.c.feature_release.desc(), fs.c.loaded_at.desc())).mappings()]
        active = next((r for r in rows if r['state'] == 'active'), None)
    return {'active_snapshot_id': active['snapshot_id'] if active else None, 'snapshots': rows}


def activate_feature_snapshot(db_url: str, snapshot_id: str) -> dict:
    """Make a loaded feature snapshot the one that answers requests. A flag, not a copy.

    Saved analyses are not touched: each carries its own feature overlay in its snapshot (A-6, FR-22). What changes
    is what a **new** analysis sees.
    """
    fs = T['feature_snapshot']
    with _engine_for(db_url).begin() as conn:
        row = conn.execute(select(fs).where(fs.c.snapshot_id == snapshot_id)).mappings().first()
        if row is None:
            known = [str(x) for x in conn.execute(select(fs.c.snapshot_id)).scalars()]
            raise EtlError(f'no UniProt feature snapshot {snapshot_id!r} is loaded; loaded: {known or "none"}')
        before = active_feature_snapshot(conn)
        if before and before['snapshot_id'] == snapshot_id:
            return {'activated': snapshot_id, 'changed': False, 'note': 'this snapshot was already the active one'}
        conn.execute(update(fs).values(state='available'))
        conn.execute(update(fs).where(fs.c.snapshot_id == snapshot_id).values(state='active'))
        return {'activated': snapshot_id, 'changed': True, 'feature_release': row['feature_release'],
                'reference_release': row['reference_release'], 'feature_count': row['feature_count'],
                'previous_snapshot_id': before['snapshot_id'] if before else None,
                'note': 'saved analyses keep the feature overlay stored with them; this changes what a new analysis '
                        'sees (A-6, FR-22)'}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--db', default='sqlite:///./degron.db', help='SQLAlchemy URL (default: SQLite file)')
    ap.add_argument('--clinvar-scope', default='in-tiles', choices=['all', 'in-tiles', 'degron-only', 'none'])
    # plan-system 3.2: a new ClinVar file is loaded beside the one in use. By default it becomes the one that answers
    # requests, as before; --clinvar-keep-active loads and compares it without changing what the instance serves.
    ap.add_argument('--clinvar-keep-active', action='store_true',
                    help='load the ClinVar file as an available snapshot and keep serving the current one')
    ap.add_argument('--clinvar-activate', metavar='SNAPSHOT_ID',
                    help='make an already loaded ClinVar snapshot the one that answers requests, and exit')
    ap.add_argument('--clinvar-snapshots', action='store_true',
                    help='list the loaded ClinVar snapshots with the difference from the active one, and exit')
    ap.add_argument('--topic', type=Path, help='path of repository root (default: found from this file)')
    ap.add_argument('--sources', type=Path)
    ap.add_argument('--params', type=Path)
    ap.add_argument('--model-dir', type=Path)
    ap.add_argument('--report', type=Path, help='also write the report as JSON to this file')
    ap.add_argument('--lora', default='auto', choices=['auto', 'yes', 'no'],
                    help='optional LoRA-D bundle: auto = load it when data/processed/lora-d-serving-v1 exists')
    # plan-system 2.4: the extended annotation layer, loaded like ClinVar as a snapshot beside the one in use.
    ap.add_argument('--features', default='auto', choices=['auto', 'yes', 'no'],
                    help='UniProt sequence features: auto = load them when the registered GFF file is on disk')
    ap.add_argument('--features-keep-active', action='store_true',
                    help='load the feature file as an available snapshot and keep serving the current one')
    ap.add_argument('--features-activate', metavar='SNAPSHOT_ID',
                    help='make an already loaded feature snapshot the one that answers requests, and exit')
    ap.add_argument('--features-snapshots', action='store_true',
                    help='list the loaded UniProt feature snapshots, and exit')
    a = ap.parse_args(argv)
    if a.features_activate or a.features_snapshots:
        try:
            out = (activate_feature_snapshot(a.db, a.features_activate) if a.features_activate
                   else list_feature_snapshots(a.db))
        except EtlError as exc:
            print(f'ETL aborted: {exc}', file=sys.stderr)
            return 2
        print(json.dumps(out, indent=2, default=str))
        if a.report:
            a.report.write_text(json.dumps(out, indent=2, default=str), encoding='utf-8')
        return 0
    if a.clinvar_activate or a.clinvar_snapshots:
        try:
            out = (activate_clinvar_snapshot(a.db, a.clinvar_activate) if a.clinvar_activate
                   else list_clinvar_snapshots(a.db))
        except EtlError as exc:
            print(f'ETL aborted: {exc}', file=sys.stderr)
            return 2
        print(json.dumps(out, indent=2, default=str))
        if a.report:
            a.report.write_text(json.dumps(out, indent=2, default=str), encoding='utf-8')
        return 0
    try:
        rep = run(a.db, a.topic, a.sources, a.params, a.clinvar_scope, a.model_dir, lora=a.lora,
                  clinvar_activate=not a.clinvar_keep_active, features=a.features,
                  features_activate=not a.features_keep_active)
    except EtlError as exc:
        print(f'ETL aborted: {exc}', file=sys.stderr)
        return 2
    print(json.dumps(rep, indent=2, default=str))
    if a.report:
        a.report.write_text(json.dumps(rep, indent=2, default=str), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())


__all__ = ['run', 'main', 'EtlError', 'LicenceBlock', 'HashMismatch', 'text', 'hashlib',
           'clinvar_difference', 'list_clinvar_snapshots', 'activate_clinvar_snapshot',
           'active_clinvar_snapshot', 'step_uniprot_features', 'read_gff_features', 'active_feature_snapshot',
           'list_feature_snapshots', 'activate_feature_snapshot', 'FEATURE_KINDS']
