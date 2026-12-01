"""Read-only reference endpoints: protein search, tiles, measured and ClinVar overlays, models, sources."""
from __future__ import annotations

import re

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from degron_footprint.errors import DomainError
from degron_footprint.provenance import build_provenance, utc_iso
from degron_footprint.sources import (
    CLINVAR_PREFIX,
    NOT_USED_SOURCES,
    SRC_ZHANG_GEO,
    SRC_ZHANG_SAT,
    STRUCTURE_PREFIX,
    UNIPROT_FEATURES_PREFIX,
)
from degron_footprint.validation import MODEL_ID_RE, check_accession, n_tiles, tile_bounds

from .. import repository as repo
from .. import structures as struct
from ..core import Core
from ..deps import get_core, get_session

router = APIRouter()
QUERY_RE = re.compile(r'^[A-Za-z0-9._\-]+$')
TILE_IN_PATH = re.compile(r'^[0-9]{1,6}$')


def _default_info(core: Core):
    lm = core.registry.default
    if lm is None:
        raise DomainError('SERVICE_UNAVAILABLE', 'No model is available, so provenance cannot be stated.', 503)
    return lm.info


def _protein(s: Session, uniprot_id: str):
    acc = check_accession(uniprot_id)
    prot = repo.get_protein(s, acc)
    if prot is None:
        raise DomainError('UNKNOWN_ACCESSION', 'This accession is not among the reviewed human proteins '
                          'loaded in this service.', 404, 'uniprot_id')
    return prot


def _tile(s: Session, uniprot_id: str, tile_index: str):
    prot = _protein(s, uniprot_id)
    if not TILE_IN_PATH.match(tile_index):
        raise DomainError('INVALID_REQUEST', 'tile_index must be a positive integer.', 422, 'tile_index')
    idx = int(tile_index)
    n_max = n_tiles(prot.length)
    tile = repo.get_tile(s, prot.uniprot_acc, idx) if 1 <= idx <= n_max else None
    if tile is None:
        msg = (f'tile_index must be between 1 and {n_max} for this protein.' if n_max
               else 'This protein is shorter than 28 residues and has no tile.')
        raise DomainError('TILE_OUT_OF_RANGE', msg, 404, 'tile_index')
    return prot, tile


def _tile_info(prot, tile) -> dict:
    return {'uniprot_id': prot.uniprot_acc, 'tile_index': tile.tile_index, 'start_pos': tile.start_pos,
            'end_pos': tile.end_pos, 'sequence': tile.sequence}


@router.get('/v1/proteins', tags=['reference'])
def search_proteins(query: str | None = Query(None), limit: int = Query(10), s: Session = Depends(get_session)):
    if query is None:
        raise DomainError('INVALID_REQUEST', 'The query parameter "query" is required.', 400, 'query')
    if not 2 <= len(query) <= 32 or not QUERY_RE.match(query):
        raise DomainError('INVALID_REQUEST', 'query must have 2 to 32 characters: letters, digits, "." "_" "-".',
                          422, 'query')
    if not 1 <= limit <= 50:
        raise DomainError('INVALID_REQUEST', 'limit must be between 1 and 50.', 422, 'limit')
    return {'items': repo.search_proteins(s, query, limit)}


@router.get('/v1/proteins/{uniprot_id}/tiles', tags=['reference'])
def list_tiles(uniprot_id: str, core: Core = Depends(get_core), s: Session = Depends(get_session)):
    prot = _protein(s, uniprot_id)
    tiles = repo.list_tiles(s, prot.uniprot_acc)
    srcs = repo.get_sources(s, [prot.source_id, SRC_ZHANG_GEO])
    return {
        'protein': repo.protein_summary(prot),
        'tiles': [{'tile_index': t.tile_index, 'start_pos': t.start_pos, 'end_pos': t.end_pos,
                   'sequence': t.sequence, 'scorable': t.scorable, 'domain_status': t.domain_status,
                   'psi_wt_measured': t.psi_wt_measured, 'reads_measured': t.reads_measured} for t in tiles],
        'provenance': build_provenance(_default_info(core), srcs),
    }


@router.get('/v1/proteins/{uniprot_id}/tiles/{tile_index}/measured', tags=['reference'])
def measured(uniprot_id: str, tile_index: str, core: Core = Depends(get_core), s: Session = Depends(get_session)):
    prot, tile = _tile(s, uniprot_id, tile_index)
    cells = repo.measured_cells(s, tile.tile_id)
    return {
        'tile': _tile_info(prot, tile),
        'cells': [{'position': c.position, 'mut_aa': c.mut_aa, 'delta_psi': c.delta_psi,
                   'in_training_set': c.in_training_set} for c in cells],
        'provenance': build_provenance(_default_info(core), repo.get_sources(s, [SRC_ZHANG_SAT])),
    }


@router.get('/v1/proteins/{uniprot_id}/tiles/{tile_index}/clinvar', tags=['reference'])
def clinvar(uniprot_id: str, tile_index: str, core: Core = Depends(get_core), s: Session = Depends(get_session)):
    prot, tile = _tile(s, uniprot_id, tile_index)
    file_date = repo.clinvar_file_date(s)
    cv_sources = [x for x in repo.servable_sources(s) if x['source_id'].startswith(CLINVAR_PREFIX)]
    if file_date is None or not cv_sources:
        raise DomainError('SERVICE_UNAVAILABLE', 'ClinVar data are not loaded in this deployment.', 503)
    start, end = tile_bounds(tile.tile_index)
    variants = repo.clinvar_variants(s, prot.uniprot_acc, start, end)
    return {
        'tile': _tile_info(prot, tile),
        'variants': [{'variation_id': v.variation_id, 'protein_pos': v.protein_pos,
                      'position': v.protein_pos - start + 1, 'ref_aa': v.ref_aa, 'alt_aa': v.alt_aa,
                      'clinsig': v.clinsig, 'review_status': v.review_status,
                      'last_evaluated': v.last_evaluated.isoformat() if v.last_evaluated else None}
                     for v in variants],
        'clinvar_file_date': file_date.isoformat(),
        'provenance': build_provenance(_default_info(core), cv_sources),
    }


EXCLUSION_REASON = {
    'sequence_changed': 'The sequence of this protein differs between the reference release served here and the '
                        'release the features were curated on, so no feature coordinate can be carried over. '
                        'Nothing was loaded for it and nothing was realigned.',
    'absent_from_feature_release': 'The release the features were curated on does not hold this protein, so there '
                                   'is nothing to carry over.',
}


@router.get('/v1/proteins/{uniprot_id}/tiles/{tile_index}/features', tags=['reference'])
def tile_features(uniprot_id: str, tile_index: str, core: Core = Depends(get_core),
                  s: Session = Depends(get_session)):
    """plan-system 2.4: the curated UniProt features that overlap the tile.

    Four outcomes are kept apart, because they mean different things to a reader: the source is not loaded at all;
    the protein is not comparable between the two releases so nothing was loaded for it; the protein is comparable
    and this tile carries no feature of these kinds; or there are features. An empty list is never used to say any
    of the first two.
    """
    prot, tile = _tile(s, uniprot_id, tile_index)
    snap = repo.active_feature_snapshot(s)
    srcs = [x for x in repo.servable_sources(s) if x['source_id'].startswith(UNIPROT_FEATURES_PREFIX)]
    if snap is None or not srcs:
        raise DomainError('SERVICE_UNAVAILABLE', 'UniProt sequence features are not loaded in this deployment.', 503)
    start, end = tile_bounds(tile.tile_index)
    excluded = repo.feature_exclusion_reason(s, prot.uniprot_acc)
    rows = [] if excluded else repo.uniprot_features(s, prot.uniprot_acc, start, end)
    features = [{'kind': f.kind, 'start_pos': f.start_pos, 'end_pos': f.end_pos,
                 'tile_start': max(1, f.start_pos - start + 1),
                 'tile_end': min(end, f.end_pos) - start + 1,
                 'note': f.note, 'evidence': f.evidence} for f in rows]
    state = ('sequence_not_comparable' if excluded else 'available' if features else 'no_match')
    reason = (EXCLUSION_REASON[excluded] if excluded
              else None if features
              else 'This protein is comparable between the two releases and the loaded release holds no feature of '
                   'these kinds in this tile. That is not evidence that the residues carry no modification.')
    return {
        'tile': _tile_info(prot, tile),
        'state': state,
        'features': features,
        'feature_release': snap.feature_release,
        'reference_release': snap.reference_release,
        'reason': reason,
        'provenance': build_provenance(_default_info(core), srcs),
    }


# --- predicted structures (plan-system 2.5) ----------------------------------------------------------------------

def _structure_sources(s: Session) -> list[dict]:
    """The registered AlphaFold source. The ETL writes it into `data_source` from `sources.yaml` like every other
    source, so the attribution the viewer shows is the one the register holds, not a copy kept in the code.

    A deployment whose ETL predates this source still has to attribute the models it serves, so the constants of
    `structures.py` stand in when the row is absent."""
    rows = [x for x in repo.servable_sources(s) if x['source_id'].startswith(STRUCTURE_PREFIX)]
    if rows:
        return rows
    return [{'source_id': 'alphafold-db', 'name': 'AlphaFold Protein Structure Database',
             'version': 'prepared snapshot on this computer', 'license_name': 'CC BY 4.0',
             'attribution_text': struct.ATTRIBUTION, 'disclaimer_text': struct.DISCLAIMER}]


def _store(core: Core) -> struct.StructureStore:
    return struct.StructureStore(core.settings.alphafold_dir)


@router.get('/v1/proteins/{uniprot_id}/structure', tags=['reference'])
def structure_info(uniprot_id: str, core: Core = Depends(get_core), s: Session = Depends(get_session)):
    """plan-system 2.5: whether a predicted model may be shown for this protein, and what it is.

    Metadata only, so a result page costs nothing until the viewer is opened. The states are kept apart for the
    same reason as the feature layer: "not prepared here", "AlphaFold has none" and "the model is of another
    sequence" are different facts, and none of them is "this protein has no structure".
    """
    prot = _protein(s, uniprot_id)
    state, reason = _store(core).state(prot.uniprot_acc, prot.sequence)
    entry = _store(core).entry(prot.uniprot_acc, prot.sequence) if state == 'available' else None
    prov = build_provenance(_default_info(core), _structure_sources(s))
    return {
        'uniprot_id': prot.uniprot_acc,
        'state': state,
        'reason': reason,
        'entry_id': entry.entry_id if entry else None,
        'alphafold_version': entry.alphafold_version if entry else None,
        'model_created': entry.model_created if entry else None,
        'residues': entry.residues if entry else None,
        'global_plddt': entry.global_plddt if entry else None,
        'plddt_fractions': entry.plddt_fractions if entry else None,
        'reference_release': prot.uniprot_release,
        'provenance': prov,
    }


@router.get('/v1/proteins/{uniprot_id}/structure/file', tags=['reference'])
def structure_file(uniprot_id: str, core: Core = Depends(get_core), s: Session = Depends(get_session)):
    """The mmCIF itself, served gzipped from disk. Requested only when the viewer is opened."""
    prot = _protein(s, uniprot_id)
    entry = _store(core).entry(prot.uniprot_acc, prot.sequence)
    if entry is None:
        state, reason = _store(core).state(prot.uniprot_acc, prot.sequence)
        raise DomainError('STRUCTURE_NOT_AVAILABLE',
                          f'No usable predicted model is available for this protein ({state}). '
                          f'{reason or ""}'.strip(), 404, 'uniprot_id')
    return Response(
        entry.file.read_bytes(),
        media_type='chemical/x-cif',
        headers={
            'Content-Encoding': 'gzip',
            'Content-Disposition': f'inline; filename="{entry.entry_id}.cif"',
            'X-Structure-Attribution': struct.ATTRIBUTION,
            'Cache-Control': 'no-store',
        },
    )


def _is_default(core: Core, m) -> bool:
    """For effect models, the one that answers requests naming no model (DF_DEFAULT_MODEL_ID may differ from the
    registry row, plan 2.12); for the gate, the registry flag."""
    if m.role == 'effect' and core.registry.default_id is not None:
        return m.model_id == core.registry.default_id
    return bool(m.is_default)


def _serving(core: Core, m) -> tuple[bool, str | None]:
    """Whether a request can use this model now, and why not (plan-system 1.1). Effect models serve when the registry
    loaded them (hash checked); the gate serves when it is the gate loaded by this process."""
    if m.role == 'gate':
        if core.gate.gate_model_id == m.model_id:
            return True, None
        return False, 'not the domain gate loaded by this service'
    if m.model_id in core.registry.models:
        return True, None
    if m.status != 'frozen':
        return False, f'model status is {m.status}; only frozen models serve'
    return False, core.registry.errors.get(m.model_id, 'not loaded by this service')


def _expected_seconds(core: Core, s: Session, m) -> float | None:
    """This process's measurement first; otherwise the median time of recent job items scored with the model (the
    worker is another process), so a slow model is announced before the first tile after a restart."""
    if m.role != 'effect':
        return None
    own = core.predictor.expected_tile_seconds(m.model_id)
    return own if own is not None else repo.recent_item_seconds(s, m.model_id)


def _summary(core: Core, s: Session, m) -> dict:
    serving, reason = _serving(core, m)
    return {'model_id': m.model_id, 'role': m.role, 'kind': m.kind, 'status': m.status,
            'is_default': _is_default(core, m), 'serving': serving, 'not_serving_reason': reason,
            'expected_tile_seconds': _expected_seconds(core, s, m)}


@router.get('/v1/models', tags=['models'])
def list_models(core: Core = Depends(get_core), s: Session = Depends(get_session)):
    return {'items': [_summary(core, s, m) for m in repo.list_model_rows(s)]}


@router.get('/v1/models/{model_id}', tags=['models'])
def model_card(model_id: str, core: Core = Depends(get_core), s: Session = Depends(get_session)):
    m = repo.get_model_row(s, model_id) if MODEL_ID_RE.fullmatch(model_id) else None
    if m is None:
        raise DomainError('MODEL_NOT_FOUND', 'No model has this id. See GET /v1/models.', 404)
    from api.dome import build_dome
    from degron_footprint.provenance import source_ref
    trained = [source_ref(x) for x in repo.get_sources(s, list(m.trained_on_sources or []))]
    metrics = dict(m.metrics or {})
    return {
        **_summary(core, s, m),
        'weights_sha256': m.weights_sha256, 'event_definition': m.event_definition,
        'domain_description': m.domain_description, 'evidence_label': m.evidence_label,
        'metrics': metrics, 'metrics_source_file': str(metrics.get('source_file', '')),
        'calibration': m.calibration, 'trained_on_sources': trained, 'card_markdown': m.card_markdown,
        'not_used_sources': [dict(x) for x in NOT_USED_SOURCES],
        'frozen_at': utc_iso(repo.aware(m.frozen_at)) if m.frozen_at else None,
        'dome': build_dome(m, trained),
    }


@router.get('/v1/sources', tags=['reference'])
def sources(request: Request, s: Session = Depends(get_session)):
    keys = ('source_id', 'name', 'version', 'citation', 'url', 'license_name', 'attribution_text', 'disclaimer_text')
    public = request.app.state.core.settings.auth_mode == 'accounts'
    return {'items': [{k: x[k] for k in keys} for x in repo.servable_sources(s, public=public)]}


def _snapshot_dict(row) -> dict:
    return {'snapshot_id': row.snapshot_id, 'clinvar_file_date': row.clinvar_file_date.isoformat(),
            'scope': row.scope, 'state': row.state, 'loaded_at': utc_iso(repo.aware(row.loaded_at)),
            'variant_count': row.variant_count}


@router.get('/v1/sources/clinvar', tags=['reference'])
def clinvar_snapshots(s: Session = Depends(get_session)):
    """plan-system 3.2: the ClinVar file in use and any loaded beside it, each with its difference from the active one.

    Reading only: a snapshot becomes the one that answers requests through the ETL (`--clinvar-activate`), never from
    the interface, because that decides what every later analysis is annotated with.
    """
    rows = repo.list_clinvar_snapshots(s)
    active = next((r for r in rows if r.state == 'active'), None)
    out: dict = {'active': _snapshot_dict(active) if active else None, 'available': []}
    for r in rows:
        if active is not None and r.snapshot_id == active.snapshot_id:
            continue
        item = _snapshot_dict(r)
        if active is not None:
            item['difference_from_active'] = repo.clinvar_difference(s, active.snapshot_id, r.snapshot_id)
        out['available'].append(item)
    out['note'] = ('A loaded snapshot does not change what this instance serves until it is activated with the ETL, '
                   'and activating one never changes a saved analysis: each keeps the ClinVar overlay stored with it.')
    return out
