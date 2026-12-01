"""Per-account quotas for DF_AUTH_MODE=accounts (FR-86, UC-17; db-design §10j).

Limits come from, in order: the account's `user_quota` row (a null field falls through), the instance default kept
in `app_setting.default_quota`, and the settings. They are checked against the **owner** of the project a request
writes to, so a member's job counts against the owner. A refusal is 409 `QUOTA_EXCEEDED` naming the limit and the
usage, and nothing is written. The local mode has no quota.
"""
from __future__ import annotations

import os
from datetime import UTC, datetime, time

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db.models import AnalysisJob, AppSetting, Project, UserQuota
from degron_footprint.errors import DomainError

from .config import Settings
from .workspace import WorkspacePathError, project_dir

FIELDS = ('max_projects', 'max_jobs_per_day', 'max_items_per_job', 'max_storage_bytes')


def defaults(s: Session, settings: Settings) -> dict[str, int]:
    base = {'max_projects': settings.quota_max_projects, 'max_jobs_per_day': settings.quota_max_jobs_per_day,
            'max_items_per_job': settings.quota_max_items_per_job,
            'max_storage_bytes': settings.quota_max_storage_bytes}
    row = s.get(AppSetting, 'default_quota')
    if row is not None and isinstance(row.value, dict):
        base.update({k: int(v) for k, v in row.value.items() if k in FIELDS and isinstance(v, int)})
    return base


def limits(s: Session, settings: Settings, user_id: str) -> dict[str, int]:
    out = defaults(s, settings)
    row = s.get(UserQuota, user_id)
    if row is not None:
        out.update({k: getattr(row, k) for k in FIELDS if getattr(row, k) is not None})
    return out


def storage_bytes(s: Session, settings: Settings, user_id: str) -> int:
    total = 0
    for pid in s.scalars(select(Project.project_id).where(Project.owner_id == user_id)):
        try:
            root = project_dir(settings.workspace_dir, pid)
        except WorkspacePathError:
            continue
        for dirpath, _dirs, files in os.walk(root):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(dirpath, f))
                except OSError:
                    pass
    return total


def usage(s: Session, settings: Settings, user_id: str) -> dict[str, int]:
    start = datetime.combine(datetime.now(UTC).date(), time.min, tzinfo=UTC)
    projects = s.scalar(select(func.count()).select_from(Project).where(Project.owner_id == user_id)) or 0
    jobs_today = s.scalar(select(func.count()).select_from(AnalysisJob).join(
        Project, Project.project_id == AnalysisJob.project_id)
        .where(Project.owner_id == user_id, AnalysisJob.created_at >= start)) or 0
    return {'projects': int(projects), 'jobs_today': int(jobs_today),
            'storage_bytes': storage_bytes(s, settings, user_id)}


def report(s: Session, settings: Settings, user_id: str) -> dict:
    return {'limits': limits(s, settings, user_id), 'usage': usage(s, settings, user_id)}


def _refuse(what: str, limit: int, used: int) -> DomainError:
    return DomainError('QUOTA_EXCEEDED', f'This would exceed the {what} limit of the project owner: limit {limit}, '
                       f'in use {used}.', 409)


def check_project(s: Session, settings: Settings, owner_id: str | None) -> None:
    if owner_id is None:
        return
    lim, n = limits(s, settings, owner_id)['max_projects'], usage(s, settings, owner_id)['projects']
    if n + 1 > lim:
        raise _refuse('projects', lim, n)


def check_jobs_today(s: Session, settings: Settings, owner_id: str | None) -> None:
    if owner_id is None:
        return
    lim = limits(s, settings, owner_id)['max_jobs_per_day']
    used = usage(s, settings, owner_id)['jobs_today']
    if used + 1 > lim:
        raise _refuse('jobs per day', lim, used)


def check_items(s: Session, settings: Settings, owner_id: str | None, items: int) -> None:
    if owner_id is None:
        return
    lim = limits(s, settings, owner_id)['max_items_per_job']
    if items > lim:
        raise _refuse('items per job', lim, items)


def check_storage(s: Session, settings: Settings, owner_id: str | None, adding: int) -> None:
    if owner_id is None:
        return
    lim = limits(s, settings, owner_id)['max_storage_bytes']
    used = storage_bytes(s, settings, owner_id)
    if used + adding > lim:
        raise _refuse('storage', lim, used)
