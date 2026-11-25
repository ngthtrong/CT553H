"""Project package: export one project as a `.zip` and import it into a **new** project (plan-system 3.6).

What the package is for: moving a project between two installations of this application, and reproducing a result on
another computer (B-5). It therefore holds everything the project owns and nothing it does not:

    manifest.json        format version, schema revision, code version, counts, and the SHA-256 of every other entry
    project.json         name, description, timestamps
    analyses.json        the saved analyses with their cells, result, provenance and annotation snapshot
    jobs.json            the jobs with their items
    datasets.json        the committed datasets with their observations
    comparisons.json     the dataset comparisons and the model comparisons
    files/<n>.csv        the original uploaded file of each dataset, byte for byte

**No model weights.** They are large and the receiving instance rebuilds them with its own ETL; the manifest records
the model id and weights hash of every analysis so that instance can check it holds the same model. An analysis whose
model is not registered there is reported as skipped rather than imported with a dangling reference.

Import never merges and never overwrites (plan 3.6): it creates a new project and regenerates every identifier, so a
package can be imported into the instance that produced it. The ids the package used are kept in the report, so a row
can still be traced back to the exporting instance.
"""
from __future__ import annotations

import hashlib
import io
import json
import uuid
import zipfile
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from db.models import (
    AnalysisCell,
    AnalysisJob,
    AnalysisRun,
    Comparison,
    ImportDataset,
    ImportObservation,
    JobItem,
    ModelComparison,
    Project,
)
from degron_footprint.constants import CODE_VERSION
from degron_footprint.errors import DomainError
from degron_footprint.provenance import utc_iso

from . import workspace_store as ws
from .workspace import dataset_relpath, resolve_stored

FORMAT_VERSION = 1
MANIFEST = 'manifest.json'
# Entries the reader accepts. Anything else in the archive is ignored rather than extracted (never trust an archive).
ENTRIES = ('project.json', 'analyses.json', 'jobs.json', 'datasets.json', 'comparisons.json')
FILE_PREFIX = 'files/'
SUFFIXES = {'.csv', '.tsv'}
# A guard against an archive that expands far beyond its size; a real project is orders of magnitude smaller.
MAX_ENTRIES = 5_000
MAX_UNCOMPRESSED = 512 * 1024 * 1024


def _iso(dt: datetime | None) -> str | None:
    return ws.iso(dt)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def schema_revision(s: Session) -> str | None:
    try:
        return s.execute(text('SELECT version_num FROM alembic_version')).scalar()
    except Exception:
        return None


# ---------------------------------------------------------------------------------------------------------- export

def _row(obj: Any, columns: tuple[str, ...]) -> dict:
    out: dict[str, Any] = {}
    for c in columns:
        v = getattr(obj, c)
        out[c] = _iso(v) if isinstance(v, datetime) else v
    return out


ANALYSIS_COLS = ('analysis_id', 'job_id', 'item_id', 'parent_analysis_id', 'model_id', 'input_kind', 'input_sequence',
                 'uniprot_acc', 'tile_index', 'domain_status', 'snapshot_version', 'result', 'provenance',
                 'annotation_snapshot', 'created_at')
CELL_COLS = ('position', 'mut_aa', 'wt_aa', 'score_raw', 'prob_calibrated', 'rank_in_tile', 'top10',
             'score_seed_sd', 'score_seed_min', 'score_seed_max')
# `cancel_requested` and the lease fields are operational, not history: an imported job starts from their defaults.
JOB_COLS = ('job_id', 'mode', 'state', 'total', 'input_snapshot', 'configuration_snapshot', 'coverage', 'model_id',
            'model_sha256', 'calibrator', 'gate_model_id', 'gate_sha256', 'priority', 'created_at', 'updated_at',
            'started_at', 'finished_at')
ITEM_COLS = ('item_id', 'ordinal', 'input_id', 'sequence', 'uniprot_acc', 'reference_release', 'tile_index',
             'start_pos', 'end_pos', 'state', 'domain_status', 'error', 'attempts', 'updated_at', 'duration_ms')
DATASET_COLS = ('dataset_id', 'name', 'revision', 'state', 'sha256', 'assay', 'assay_version', 'endpoint', 'units',
                'source', 'reference_description', 'compatibility', 'rights_note', 'committable', 'counts',
                'validation_report', 'created_at', 'committed_at')
OBS_COLS = ('row_number', 'peptide_id', 'wt_sequence', 'position', 'wt_aa', 'mut_aa', 'replicate_id',
            'observed_value', 'missing_reason', 'uniprot_acc', 'reference_release', 'start_pos')
COMPARISON_COLS = ('comparison_id', 'analysis_id', 'dataset_id', 'replicate_id', 'aggregation', 'compatible',
                   'matched', 'counts', 'mae', 'spearman', 'metric_unavailable_reason', 'rows', 'provenance',
                   'created_at')
MODEL_COMPARISON_COLS = ('comparison_id', 'analysis_a', 'analysis_b', 'sequence_sha256', 'metrics', 'disagreements',
                         'provenance', 'created_at')


def build(s: Session, project_id: str, workspace_dir: Path, *, generated_at: datetime | None = None) -> bytes:
    """The package of one project. Only committed datasets travel: a staged preview is not project history."""
    p = ws.get_project(s, project_id)
    now = generated_at or datetime.now(UTC)

    runs = list(s.scalars(select(AnalysisRun).where(AnalysisRun.project_id == project_id)
                          .order_by(AnalysisRun.created_at, AnalysisRun.analysis_id)))
    analyses = []
    for r in runs:
        cells = list(s.scalars(select(AnalysisCell).where(AnalysisCell.analysis_id == r.analysis_id)
                               .order_by(AnalysisCell.position, AnalysisCell.mut_aa)))
        analyses.append({**_row(r, ANALYSIS_COLS), 'cells': [_row(c, CELL_COLS) for c in cells]})

    jobs = []
    for j in s.scalars(select(AnalysisJob).where(AnalysisJob.project_id == project_id)
                       .order_by(AnalysisJob.created_at, AnalysisJob.job_id)):
        items = list(s.scalars(select(JobItem).where(JobItem.job_id == j.job_id).order_by(JobItem.ordinal)))
        jobs.append({**_row(j, JOB_COLS), 'items': [_row(i, ITEM_COLS) for i in items]})

    datasets: list[dict] = []
    files: dict[str, bytes] = {}
    for d in s.scalars(select(ImportDataset).where(ImportDataset.project_id == project_id,
                                                   ImportDataset.state == 'committed')
                       .order_by(ImportDataset.created_at, ImportDataset.dataset_id)):
        obs = list(s.scalars(select(ImportObservation).where(ImportObservation.dataset_id == d.dataset_id)
                             .order_by(ImportObservation.row_number, ImportObservation.observation_id)))
        name_in_zip = f'{FILE_PREFIX}{len(files)}{Path(d.file_path).suffix or ".csv"}'
        entry: str | None = name_in_zip
        try:
            files[name_in_zip] = resolve_stored(workspace_dir, d.file_path).read_bytes()
        except (OSError, ValueError):
            entry = None                     # the row travels without its file; the import reports it as incomplete
        datasets.append({**_row(d, DATASET_COLS), 'observations': [_row(o, OBS_COLS) for o in obs], 'file': entry})

    comparisons = [_row(c, COMPARISON_COLS) for c in
                   s.scalars(select(Comparison).where(Comparison.project_id == project_id)
                             .order_by(Comparison.created_at, Comparison.comparison_id))]
    model_comparisons = [_row(c, MODEL_COMPARISON_COLS) for c in
                         s.scalars(select(ModelComparison).where(ModelComparison.project_id == project_id)
                                   .order_by(ModelComparison.created_at, ModelComparison.comparison_id))]

    payload = {
        'project.json': {'name': p.name, 'description': p.description or '',
                         'created_at': _iso(p.created_at), 'updated_at': _iso(p.updated_at)},
        'analyses.json': analyses,
        'jobs.json': jobs,
        'datasets.json': datasets,
        'comparisons.json': {'comparisons': comparisons, 'model_comparisons': model_comparisons},
    }
    blobs = {name: json.dumps(value, sort_keys=True, separators=(',', ':')).encode() for name, value in payload.items()}
    blobs.update(files)

    manifest = {
        'format_version': FORMAT_VERSION,
        'schema_revision': schema_revision(s),
        'code_version': CODE_VERSION,
        'created_at': utc_iso(now),
        'source_project_name': p.name,
        'source_project_id': p.project_id,
        # the models the analyses were produced with, so the receiving instance can check it holds the same ones
        'models': sorted({(a['model_id'], (a['provenance'] or {}).get('weights_sha256', '')) for a in analyses}),
        'counts': {'analyses': len(analyses), 'jobs': len(jobs),
                   'job_items': sum(len(j['items']) for j in jobs), 'datasets': len(datasets),
                   'observations': sum(len(d['observations']) for d in datasets),
                   'comparisons': len(comparisons), 'model_comparisons': len(model_comparisons),
                   'files': len(files)},
        'entries': {name: {'sha256': sha256(b), 'bytes': len(b)} for name, b in sorted(blobs.items())},
        'note': 'No model weights: the receiving instance rebuilds them with its own ETL and checks the model id and '
                'weights hash recorded here.',
    }

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr(MANIFEST, json.dumps(manifest, indent=1, sort_keys=True))
        for name in sorted(blobs):
            z.writestr(name, blobs[name])
    return buf.getvalue()


# ---------------------------------------------------------------------------------------------------------- import

@dataclass
class Report:
    project: dict = field(default_factory=dict)
    package: dict = field(default_factory=dict)
    imported: dict = field(default_factory=dict)
    skipped: list = field(default_factory=list)

    def skip(self, kind: str, reason: str, source_id: str | None = None, label: str | None = None,
             detail: str | None = None) -> None:
        row: dict[str, Any] = {'kind': kind, 'reason': reason}
        if source_id:
            row['source_id'] = source_id
        if label:
            row['label'] = label
        if detail:
            row['detail'] = detail
        self.skipped.append(row)


def _bad(message: str, field_name: str | None = 'file') -> DomainError:
    return DomainError('INVALID_PACKAGE', message, 422, field_name)


def read(data: bytes, *, expected_schema: str | None) -> tuple[dict, dict[str, bytes]]:
    """Open an archive and return (manifest, blobs) once every claim in the manifest checks out.

    Refuses a package whose manifest is missing, unparsable, of another format version, of another schema revision, or
    whose entries do not hash to what it says. Nothing is written before this returns (DATA-07, DATA-08).
    """
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as exc:
        raise _bad(f'The file is not a readable package: {exc}.') from None
    with z:
        infos = z.infolist()
        if len(infos) > MAX_ENTRIES:
            raise _bad(f'The package holds {len(infos)} entries; at most {MAX_ENTRIES} are read.')
        total = sum(i.file_size for i in infos)
        if total > MAX_UNCOMPRESSED:
            raise _bad(f'The package expands to {total} bytes; at most {MAX_UNCOMPRESSED} are read.')
        names = {i.filename for i in infos}
        if MANIFEST not in names:
            raise _bad('The package has no manifest.json.')
        try:
            manifest = json.loads(z.read(MANIFEST))
        except (ValueError, UnicodeDecodeError) as exc:
            raise _bad(f'manifest.json is not readable JSON: {exc}.') from None
        if not isinstance(manifest, dict):
            raise _bad('manifest.json must be an object.')

        if manifest.get('format_version') != FORMAT_VERSION:
            raise _bad(f'The package declares format version {manifest.get("format_version")!r}; this instance reads '
                       f'version {FORMAT_VERSION}.')
        got, want = manifest.get('schema_revision'), expected_schema
        if want is not None and got != want:
            raise _bad(f'The package was written on database schema {got!r}; this instance runs {want!r}. Migrate the '
                       f'instance that produced it, or export the project again after migrating.')

        entries = manifest.get('entries')
        if not isinstance(entries, dict) or not entries:
            raise _bad('manifest.json lists no entries.')
        blobs: dict[str, bytes] = {}
        for name, meta in sorted(entries.items()):
            if name == MANIFEST or not isinstance(meta, dict):
                raise _bad(f'manifest.json lists {name!r} in a form this instance does not read.')
            if name not in ENTRIES and not (name.startswith(FILE_PREFIX) and Path(name).suffix in SUFFIXES):
                raise _bad(f'The package lists an entry this instance does not read: {name!r}.')
            if '..' in name or name.startswith('/'):
                raise _bad(f'The package lists an unsafe entry name: {name!r}.')
            if name not in names:
                raise _bad(f'The package lists {name!r} in its manifest but does not contain it.')
            raw = z.read(name)
            if sha256(raw) != meta.get('sha256'):
                raise _bad(f'{name} does not match the SHA-256 recorded in the manifest: the package is damaged or '
                           f'was modified after it was written.')
            blobs[name] = raw
        for required in ('project.json', 'analyses.json'):
            if required not in blobs:
                raise _bad(f'The package has no {required}.')
    return manifest, blobs


def _json(blobs: dict[str, bytes], name: str, default: Any) -> Any:
    if name not in blobs:
        return default
    try:
        return json.loads(blobs[name])
    except (ValueError, UnicodeDecodeError) as exc:
        raise _bad(f'{name} is not readable JSON: {exc}.') from None


def restore(s: Session, data: bytes, workspace_dir: Path, *, known_models: dict[str, str],
            expected_schema: str | None, now: datetime | None = None) -> Report:
    """Create a new project from a package. `known_models` maps model id → weights SHA-256 on this instance."""
    manifest, blobs = read(data, expected_schema=expected_schema)
    stamp = now or datetime.now(UTC)
    rep = Report()
    rep.package = {k: manifest.get(k) for k in
                   ('format_version', 'schema_revision', 'code_version', 'created_at', 'source_project_name')}

    meta = _json(blobs, 'project.json', {})
    name = str(meta.get('name') or manifest.get('source_project_name') or 'Imported project')[:200] or 'Imported'
    pid = str(uuid.uuid4())
    s.add(Project(project_id=pid, name=name, description=str(meta.get('description') or '')[:2000],
                  deletion_state='active', created_at=stamp, updated_at=stamp))
    s.flush()

    # --- jobs first: an analysis may point at one
    job_map: dict[str, str] = {}
    item_map: dict[tuple[str, str], str] = {}
    n_items = 0
    for j in _json(blobs, 'jobs.json', []):
        if j.get('model_id') not in known_models:
            rep.skip('job', 'model_not_registered', j.get('job_id'), j.get('mode'),
                     f'model {j.get("model_id")!r} is not registered on this instance')
            continue
        new_job = str(uuid.uuid4())
        job_map[str(j['job_id'])] = new_job
        s.add(AnalysisJob(job_id=new_job, project_id=pid,
                          **{k: j.get(k) for k in JOB_COLS
                             if k not in ('job_id', 'created_at', 'updated_at', 'started_at', 'finished_at')},
                          created_at=stamp, updated_at=stamp,
                          started_at=stamp if j.get('started_at') else None,
                          finished_at=stamp if j.get('finished_at') else None))
        s.flush()
        for i in j.get('items') or []:
            item_map[(str(j['job_id']), str(i['item_id']))] = str(i['item_id'])
            s.add(JobItem(job_id=new_job, **{k: i.get(k) for k in ITEM_COLS if k != 'updated_at'}, updated_at=stamp))
            n_items += 1
        s.flush()

    # --- analyses
    analysis_map: dict[str, str] = {}
    deferred_parents: list[tuple[str, str]] = []
    for a in _json(blobs, 'analyses.json', []):
        src = str(a.get('analysis_id'))
        label = (f'{a.get("uniprot_acc")} tile {a.get("tile_index")}' if a.get('uniprot_acc') else 'typed tile')
        model_id = a.get('model_id')
        if model_id not in known_models:
            rep.skip('analysis', 'model_not_registered', src, label,
                     f'model {model_id!r} is not registered on this instance')
            continue
        want_hash = ((a.get('provenance') or {}).get('weights_sha256') or '')
        if want_hash and known_models[model_id] and want_hash != known_models[model_id]:
            rep.skip('analysis', 'weights_hash_differs', src, label,
                     f'model {model_id} has weights {known_models[model_id][:12]}… here and {want_hash[:12]}… in the '
                     f'package: the numbers would not be reproducible')
            continue
        job_id = job_map.get(str(a.get('job_id'))) if a.get('job_id') else None
        if a.get('job_id') and job_id is None:
            rep.skip('analysis', 'parent_missing', src, label, 'its job was not imported')
            continue
        new_id = str(uuid.uuid4())
        analysis_map[src] = new_id
        if a.get('parent_analysis_id'):
            deferred_parents.append((new_id, str(a['parent_analysis_id'])))
        s.add(AnalysisRun(analysis_id=new_id, project_id=pid, job_id=job_id,
                          item_id=a.get('item_id') if job_id else None,
                          parent_analysis_id=None,
                          **{k: a.get(k) for k in ANALYSIS_COLS
                             if k not in ('analysis_id', 'job_id', 'item_id', 'parent_analysis_id', 'created_at')},
                          created_at=stamp))
        s.flush()
        for c in a.get('cells') or []:
            s.add(AnalysisCell(analysis_id=new_id, **{k: c.get(k) for k in CELL_COLS}))
        s.flush()
    for new_id, old_parent in deferred_parents:                  # lineage within the package only
        row = s.get(AnalysisRun, new_id)
        if row is not None:
            row.parent_analysis_id = analysis_map.get(old_parent)

    # --- datasets and their files
    dataset_map: dict[str, str] = {}
    n_obs = n_files = 0
    for d in _json(blobs, 'datasets.json', []):
        src = str(d.get('dataset_id'))
        entry = d.get('file')
        if not entry or entry not in blobs:
            rep.skip('dataset', 'file_missing', src, d.get('name'),
                     'the package does not carry the uploaded file, so the dataset would not be reproducible')
            continue
        raw = blobs[entry]
        if d.get('sha256') and sha256(raw) != d['sha256']:
            rep.skip('dataset', 'file_missing', src, d.get('name'),
                     'the carried file does not match the hash the dataset recorded when it was committed')
            continue
        new_id = str(uuid.uuid4())
        rel = dataset_relpath(pid, new_id, Path(entry).suffix)
        path = resolve_stored(workspace_dir, rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        n_files += 1
        dataset_map[src] = new_id
        s.add(ImportDataset(dataset_id=new_id, project_id=pid, file_path=rel,
                            **{k: d.get(k) for k in DATASET_COLS
                               if k not in ('dataset_id', 'created_at', 'committed_at')},
                            created_at=stamp, committed_at=stamp))
        s.flush()
        for o in d.get('observations') or []:
            s.add(ImportObservation(observation_id=str(uuid.uuid4()), dataset_id=new_id,
                                    **{k: o.get(k) for k in OBS_COLS}))
            n_obs += 1
        s.flush()

    # --- comparisons: only those whose both sides came across
    comp = _json(blobs, 'comparisons.json', {})
    n_comp = n_model_comp = 0
    for c in (comp.get('comparisons') or []):
        a_new, d_new = analysis_map.get(str(c.get('analysis_id'))), dataset_map.get(str(c.get('dataset_id')))
        if a_new is None or d_new is None:
            rep.skip('comparison', 'analysis_missing' if a_new is None else 'dataset_missing',
                     c.get('comparison_id'), None, 'one side of the comparison was not imported')
            continue
        s.add(Comparison(comparison_id=str(uuid.uuid4()), project_id=pid, analysis_id=a_new, dataset_id=d_new,
                         **{k: c.get(k) for k in COMPARISON_COLS
                            if k not in ('comparison_id', 'analysis_id', 'dataset_id', 'created_at')},
                         created_at=stamp))
        n_comp += 1
    for c in (comp.get('model_comparisons') or []):
        a_new, b_new = analysis_map.get(str(c.get('analysis_a'))), analysis_map.get(str(c.get('analysis_b')))
        if a_new is None or b_new is None:
            rep.skip('model_comparison', 'analysis_missing', c.get('comparison_id'), None,
                     'one of the two analyses was not imported')
            continue
        s.add(ModelComparison(comparison_id=str(uuid.uuid4()), project_id=pid, analysis_a=a_new, analysis_b=b_new,
                              **{k: c.get(k) for k in MODEL_COMPARISON_COLS
                                 if k not in ('comparison_id', 'analysis_a', 'analysis_b', 'created_at')},
                              created_at=stamp))
        n_model_comp += 1
    s.flush()

    rep.imported = {'analyses': len(analysis_map), 'jobs': len(job_map), 'job_items': n_items,
                    'datasets': len(dataset_map), 'observations': n_obs, 'comparisons': n_comp,
                    'model_comparisons': n_model_comp, 'files': n_files}
    rep.project = ws.project_dict(s, ws.get_project(s, pid))
    return rep


__all__ = ['FORMAT_VERSION', 'MANIFEST', 'Report', 'build', 'read', 'restore', 'schema_revision', 'sha256']
