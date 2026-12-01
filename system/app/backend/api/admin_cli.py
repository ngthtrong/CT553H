"""Operator commands for the account mode (D-S1 `public` profile, db-design §10j).

    python -m api.admin_cli create-admin --email admin@example.org --display-name "Trọng" [--password-stdin]
    python -m api.admin_cli assign-owner --email admin@example.org [--dry-run]

Inside the Docker stack: `docker compose exec api python -m api.admin_cli assign-owner --email … --dry-run`.

`create-admin` makes the first administrator of an instance, active at once (no e-mail verification): the password
is asked twice on the terminal, or read from standard input with `--password-stdin` — never from an argument, which
would land in the shell history and the process list. It obeys the password rules of FR-73.

`assign-owner` gives every project that has no owner — all projects of a local installation, since the local profile
never sets `project.owner_id` — to one **active administrator** account. It is what an operator runs once when an
existing installation moves to `DF_AUTH_MODE=accounts`; migration 0012 deliberately does not do it. `--dry-run`
reports how many projects would change and writes nothing. The output holds counts and the account id only, never a
project name, a sequence or the e-mail address (NFR-09), and the real run leaves one `projects_assigned` entry in
the audit log.

Lives in the backend package rather than `ops/` (the plan named `python -m ops.assign_owner`) because it needs the
database models and must run inside the `api` container, which does not carry `ops/` (DEVIATIONS §34).
"""
from __future__ import annotations

import argparse
import getpass
import sys
from collections.abc import Sequence
from datetime import UTC, datetime

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from api.config import Settings
from db.models import AppUser, AuditLog, Project
from db.session import make_engine, make_session_factory
from degron_footprint.errors import DomainError


class AdminCliError(Exception):
    pass


def assign_owner(session: Session, email: str, *, dry_run: bool) -> dict:
    """Assign every project without an owner to the active administrator `email`. Returns counts and the user id."""
    address = email.strip().lower()
    user = session.scalar(select(AppUser).where(AppUser.email == address))
    if user is None:
        raise AdminCliError('no account has that e-mail address')
    if user.role != 'admin' or user.state != 'active':
        raise AdminCliError(f'the account must be an active administrator (role={user.role}, state={user.state})')
    unowned = session.scalar(select(func.count()).select_from(Project).where(Project.owner_id.is_(None))) or 0
    result = {'user_id': user.user_id, 'projects_without_owner': unowned, 'assigned': 0, 'dry_run': dry_run}
    if dry_run or unowned == 0:
        return result
    done = session.execute(update(Project).where(Project.owner_id.is_(None)).values(owner_id=user.user_id))
    assigned = int(getattr(done, 'rowcount', 0))
    session.add(AuditLog(at=datetime.now(UTC), actor_id=user.user_id, action='projects_assigned',
                         target_id=user.user_id, detail={'count': assigned}))
    session.commit()
    result['assigned'] = assigned
    return result


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog='python -m api.admin_cli',
                                 description='Operator commands for DF_AUTH_MODE=accounts.')
    sub = ap.add_subparsers(dest='command', required=True)
    a = sub.add_parser('assign-owner', help='give every project without an owner to one active administrator')
    a.add_argument('--email', required=True, help='e-mail address of an active administrator account')
    a.add_argument('--dry-run', action='store_true', help='report what would change and write nothing')
    c = sub.add_parser('create-admin', help='make an active administrator account')
    c.add_argument('--email', required=True)
    c.add_argument('--display-name', required=True)
    c.add_argument('--password-stdin', action='store_true', help='read the password from standard input')
    ap.add_argument('--database-url', help='defaults to DF_DATABASE_URL')
    return ap


def _read_password(from_stdin: bool, stdin=sys.stdin) -> str:
    if from_stdin:
        return stdin.readline().rstrip('\n')
    first = getpass.getpass('Password: ')
    if getpass.getpass('Repeat it: ') != first:
        raise AdminCliError('the two passwords differ')
    return first


def create_admin(session: Session, email: str, name: str, password: str) -> str:
    from api import auth
    try:
        address = auth.normalise_email(email)
        user = auth.create_admin(session, address, auth.display_name(name), password)
    except DomainError as exc:
        raise AdminCliError(exc.message) from None
    session.commit()
    return user.user_id


def main(argv: Sequence[str] | None = None, *, out=sys.stdout, stdin=sys.stdin) -> int:
    args = build_parser().parse_args(argv)
    url = args.database_url or Settings().database_url
    engine = make_engine(url)
    try:
        with make_session_factory(engine)() as session:
            if args.command == 'create-admin':
                uid = create_admin(session, args.email, args.display_name, _read_password(args.password_stdin, stdin))
                print(f'created administrator account {uid}', file=out)
                return 0
            r = assign_owner(session, args.email, dry_run=args.dry_run)
    except AdminCliError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2
    finally:
        engine.dispose()
    verb = 'would assign' if r['dry_run'] else 'assigned'
    n = r['projects_without_owner'] if r['dry_run'] else r['assigned']
    print(f'{verb} {n} project(s) without an owner to account {r["user_id"]}', file=out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
