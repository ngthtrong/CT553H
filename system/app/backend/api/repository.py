"""Read and write access to the database. Plain functions over a Session; no request or HTTP types here."""
from __future__ import annotations

import hashlib
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from db.models import (
    ClinvarSnapshot,
    ClinvarVariant,
    DataSource,
    FeatureProteinExcluded,
    FeatureSnapshot,
    MeasuredCell,
    ModelVersion,
    PredictionCell,
    PredictionRun,
    Protein,
    Tile,
    UniprotFeature,
)
from degron_footprint.validation import n_tiles


def source_dict(row: DataSource) -> dict:
    return {
        'source_id': row.source_id, 'name': row.name, 'version': row.version, 'citation': row.citation,
        'url': row.url, 'license_name': row.license_name, 'attribution_text': row.attribution_text,
        'disclaimer_text': row.disclaimer_text, 'redistribution_ok': row.redistribution_ok,
    }


def get_sources(s: Session, ids: list[str]) -> list[dict]:
    """Sources by id, in the order asked; unknown ids are skipped (a deployment may not have loaded them)."""
    rows = {r.source_id: r for r in s.execute(select(DataSource).where(DataSource.source_id.in_(ids))).scalars()}
    return [source_dict(rows[i]) for i in ids if i in rows and rows[i].redistribution_ok]


PUBLIC_LICENSE_CLASSES = ('open', 'attribution_required')


def servable_sources(s: Session, public: bool = False) -> list[dict]:
    """Sources the API may name. `public` (DF_AUTH_MODE=accounts, the internet-facing demo; block D, D9) also demands a
    licence class that allows public redistribution, so a source whose terms are unknown or internal-only is never
    listed there even if its redistribution flag were set by mistake (R-6)."""
    stmt = select(DataSource).where(DataSource.redistribution_ok.is_(True))
    if public:
        stmt = stmt.where(DataSource.license_class.in_(PUBLIC_LICENSE_CLASSES))
    return [source_dict(r) for r in s.execute(stmt.order_by(DataSource.source_id)).scalars()]


# ----------------------------------------------------------------- proteins and tiles
def get_protein(s: Session, acc: str) -> Protein | None:
    return s.get(Protein, acc)


def protein_summary(p: Protein) -> dict:
    return {'uniprot_id': p.uniprot_acc, 'gene_symbol': p.gene_symbol, 'protein_name': p.protein_name,
            'length': p.length, 'n_tiles': n_tiles(p.length)}


def _like_escape(text: str) -> str:
    return text.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')


def search_proteins(s: Session, query: str, limit: int) -> list[dict]:
    """Gene symbol or accession; exact match first, then prefix; ties by gene then accession."""
    q = query.upper()
    like = _like_escape(q) + '%'
    gene_u = func.upper(Protein.gene_symbol)
    acc_u = func.upper(Protein.uniprot_acc)
    stmt = (select(Protein)
            .where(or_(gene_u.like(like, escape='\\'), acc_u.like(like, escape='\\')))
            .limit(500))
    rows = list(s.execute(stmt).scalars())

    def rank(p: Protein) -> tuple[int, str, str]:
        g = (p.gene_symbol or '').upper()
        a = p.uniprot_acc.upper()
        score = 0 if g == q else 1 if a == q else 2 if g.startswith(q) else 3
        return score, g or '~', a
    rows.sort(key=rank)
    return [protein_summary(p) for p in rows[:limit]]


def get_tile(s: Session, acc: str, tile_index: int) -> Tile | None:
    return s.execute(select(Tile).where(Tile.uniprot_acc == acc, Tile.tile_index == tile_index)).scalar_one_or_none()


def tile_by_id(s: Session, tile_id: int) -> Tile | None:
    return s.get(Tile, tile_id)


def list_tiles(s: Session, acc: str) -> list[Tile]:
    return list(s.execute(select(Tile).where(Tile.uniprot_acc == acc).order_by(Tile.tile_index)).scalars())


def tile_is_training(s: Session, tile_id: int) -> bool:
    return s.execute(select(MeasuredCell.tile_id).where(
        MeasuredCell.tile_id == tile_id, MeasuredCell.in_training_set.is_(True)).limit(1)).first() is not None


def training_tile_sequences(s: Session) -> frozenset[str]:
    """Sequences of the tiles the npz model was trained on (any measured cell flagged in_training_set: 176 peptides).
    Used to warn TRAINING_PEPTIDE for typed input that repeats one of them (plan-system 1.5)."""
    q = (select(Tile.sequence).join(MeasuredCell, MeasuredCell.tile_id == Tile.tile_id)
         .where(MeasuredCell.in_training_set.is_(True)).distinct())
    return frozenset(s.execute(q).scalars())


def recent_item_seconds(s: Session, model_id: str, window: int = 20) -> float | None:
    """Median worker time (s) of the last succeeded job items scored with this model, any process (plan-system 1.1).
    Includes the item's database work, so it slightly overstates the model's own time."""
    from db.models import AnalysisJob, JobItem
    ms = sorted(x for x in s.scalars(select(JobItem.duration_ms).join(AnalysisJob, AnalysisJob.job_id == JobItem.job_id)
                          .where(AnalysisJob.model_id == model_id, JobItem.state == 'succeeded',
                                 JobItem.duration_ms.is_not(None))
                          .order_by(JobItem.updated_at.desc()).limit(window)).all() if x is not None)
    if not ms:
        return None
    mid = len(ms) // 2
    return round((ms[mid] if len(ms) % 2 else (ms[mid - 1] + ms[mid]) / 2) / 1000, 3)


def measured_cells(s: Session, tile_id: int) -> list[MeasuredCell]:
    return list(s.execute(select(MeasuredCell).where(MeasuredCell.tile_id == tile_id)
                          .order_by(MeasuredCell.position, MeasuredCell.mut_aa)).scalars())


def active_clinvar_snapshot(s: Session) -> ClinvarSnapshot | None:
    """The snapshot that answers requests (migration 0009, plan-system 3.2). At most one row can be active."""
    return s.execute(select(ClinvarSnapshot).where(ClinvarSnapshot.state == 'active')).scalars().first()


def list_clinvar_snapshots(s: Session) -> list[ClinvarSnapshot]:
    return list(s.execute(select(ClinvarSnapshot)
                          .order_by(ClinvarSnapshot.clinvar_file_date.desc(),
                                    ClinvarSnapshot.loaded_at.desc())).scalars())


def clinvar_difference(s: Session, active_id: str, other_id: str) -> dict:
    """How another loaded snapshot differs from the active one (plan-system 3.2, DATA-05).

    Both were loaded with their own `--clinvar-scope`, which the caller shows beside the numbers: comparing two
    snapshots loaded for different regions would count a difference of scope as a difference of data.
    """
    cols = (ClinvarVariant.variation_id, ClinvarVariant.uniprot_acc, ClinvarVariant.protein_pos,
            ClinvarVariant.ref_aa, ClinvarVariant.alt_aa, ClinvarVariant.clinsig)
    old = {r.variation_id: r for r in s.execute(select(*cols).where(ClinvarVariant.snapshot_id == active_id))}
    new = {r.variation_id: r for r in s.execute(select(*cols).where(ClinvarVariant.snapshot_id == other_id))}
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    reclassified = [v for v in sorted(set(old) & set(new)) if old[v].clinsig != new[v].clinsig]

    def sample(vids: list[int], side: dict, with_before: bool = False) -> list[dict]:
        out = []
        for v in vids[:20]:
            r = side[v]
            row = {'variation_id': v, 'uniprot_acc': r.uniprot_acc, 'protein_pos': r.protein_pos,
                   'ref_aa': r.ref_aa, 'alt_aa': r.alt_aa, 'clinsig': r.clinsig}
            if with_before:
                row['clinsig_before'] = old[v].clinsig
            out.append(row)
        return out

    return {
        'counts': {'old_total': len(old), 'new_total': len(new), 'added': len(added), 'removed': len(removed),
                   'reclassified': len(reclassified),
                   'unchanged': len(set(old) & set(new)) - len(reclassified)},
        'added': sample(added, new),
        'removed': sample(removed, old),
        'reclassified': sample(reclassified, new, with_before=True),
        'truncated': {'added': max(0, len(added) - 20), 'removed': max(0, len(removed) - 20),
                      'reclassified': max(0, len(reclassified) - 20)},
    }


def clinvar_variants(s: Session, acc: str, start: int, end: int) -> list[ClinvarVariant]:
    """Variants of the **active** snapshot only: an available one is there to be compared, not to be served."""
    active = active_clinvar_snapshot(s)
    if active is None:
        return []
    return list(s.execute(select(ClinvarVariant).where(
        ClinvarVariant.snapshot_id == active.snapshot_id,
        ClinvarVariant.uniprot_acc == acc, ClinvarVariant.protein_pos.between(start, end))
        .order_by(ClinvarVariant.protein_pos, ClinvarVariant.variation_id)).scalars())


def clinvar_file_date(s: Session) -> date | None:
    """The date of the active snapshot. Before migration 0009 this was max() over the one table that existed."""
    active = active_clinvar_snapshot(s)
    return active.clinvar_file_date if active else None


# ----------------------------------------------------------------- uniprot features (plan-system 2.4)
def active_feature_snapshot(s: Session) -> FeatureSnapshot | None:
    """The feature snapshot that answers requests (migration 0010). At most one row can be active."""
    return s.execute(select(FeatureSnapshot).where(FeatureSnapshot.state == 'active')).scalars().first()


def list_feature_snapshots(s: Session) -> list[FeatureSnapshot]:
    return list(s.execute(select(FeatureSnapshot)
                          .order_by(FeatureSnapshot.feature_release.desc(),
                                    FeatureSnapshot.loaded_at.desc())).scalars())


def uniprot_features(s: Session, acc: str, start: int, end: int) -> list[UniprotFeature]:
    """Features of the **active** snapshot that overlap [start, end] in the protein.

    Overlap, not containment: a domain of 300 residues that covers the tile is as relevant as a modified residue
    inside it. The coordinates are the ones the feature release states; nothing is shifted here (plan-system 2.4).
    """
    active = active_feature_snapshot(s)
    if active is None:
        return []
    return list(s.execute(select(UniprotFeature).where(
        UniprotFeature.snapshot_id == active.snapshot_id, UniprotFeature.uniprot_acc == acc,
        UniprotFeature.start_pos <= end, UniprotFeature.end_pos >= start)
        .order_by(UniprotFeature.start_pos, UniprotFeature.end_pos, UniprotFeature.kind,
                  UniprotFeature.feature_index)).scalars())


def feature_exclusion_reason(s: Session, acc: str) -> str | None:
    """Why the active snapshot loaded no feature for this protein, or None when it was comparable.

    `sequence_changed` — the protein's sequence differs between the reference release and the feature release, so
    no coordinate can be carried over. `absent_from_feature_release` — the feature release does not hold the
    protein at all. Either way the honest answer is "not comparable", never "no features" (FR-65).
    """
    active = active_feature_snapshot(s)
    if active is None:
        return None
    return s.execute(select(FeatureProteinExcluded.reason).where(
        FeatureProteinExcluded.snapshot_id == active.snapshot_id,
        FeatureProteinExcluded.uniprot_acc == acc)).scalars().first()


# ----------------------------------------------------------------- models
def list_model_rows(s: Session) -> list[ModelVersion]:
    rows = list(s.execute(select(ModelVersion).order_by(ModelVersion.model_id)).scalars())
    rows.sort(key=lambda m: (not m.is_default, m.role, m.model_id))
    return rows


def get_model_row(s: Session, model_id: str) -> ModelVersion | None:
    return s.get(ModelVersion, model_id)


# ----------------------------------------------------------------- shared runs
def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_run(s: Session, *, run_id: str, input_kind: str, tile_id: int | None, sequence: str, model_id: str,
               gate_model_id: str | None, domain_status: str, warning_codes: list[str], token_hash: str,
               created_at: datetime, expires_at: datetime, cells: list[dict]) -> None:
    s.add(PredictionRun(run_id=run_id, input_kind=input_kind, tile_id=tile_id, input_sequence=sequence,
                        model_id=model_id, gate_model_id=gate_model_id, domain_status=domain_status,
                        warnings=warning_codes, share_token_hash=token_hash, created_at=created_at,
                        expires_at=expires_at))
    s.flush()
    s.add_all([PredictionCell(run_id=run_id, position=c['position'], mut_aa=c['mut_aa'], score_raw=c['score_dpsi_raw'],
                              prob_calibrated=c['p_dpsi_ge_1_calibrated'], rank_in_tile=c['rank_in_tile'],
                              score_seed_sd=c.get('score_seed_sd'), score_seed_min=c.get('score_seed_min'),
                              score_seed_max=c.get('score_seed_max'))
               for c in cells])


def get_run(s: Session, run_id: str) -> PredictionRun | None:
    return s.get(PredictionRun, run_id)


def run_cells(s: Session, run_id: str) -> list[PredictionCell]:
    return list(s.execute(select(PredictionCell).where(PredictionCell.run_id == run_id)
                          .order_by(PredictionCell.position, PredictionCell.mut_aa)).scalars())


def delete_run(s: Session, run_id: str) -> None:
    s.execute(delete(PredictionCell).where(PredictionCell.run_id == run_id))
    s.execute(delete(PredictionRun).where(PredictionRun.run_id == run_id))


def purge_expired(s: Session, now: datetime | None = None) -> int:
    """Delete shared runs past their expiry; their cells go with them (NFR-10)."""
    now = now or datetime.now(UTC)
    ids = list(s.execute(select(PredictionRun.run_id).where(PredictionRun.expires_at < now)).scalars())
    for rid in ids:
        delete_run(s, rid)
    return len(ids)


def aware(dt: datetime) -> datetime:
    """SQLite returns naive datetimes; they are stored as UTC."""
    return dt if dt.tzinfo else dt.replace(tzinfo=UTC)


def new_expiry(created: datetime, days: int) -> datetime:
    return created + timedelta(days=days)
