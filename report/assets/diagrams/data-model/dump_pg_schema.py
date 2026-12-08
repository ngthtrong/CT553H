"""Write pg-schema.json from a PostgreSQL database that was migrated to head.

Use an empty throwaway database, never the working one. From the repository root:

    docker run -d --rm --name df-erd-throwaway -e POSTGRES_PASSWORD=tmp -e POSTGRES_DB=erd \
        -p 127.0.0.1:55439:5432 postgres:16-alpine
    export DF_DATABASE_URL=postgresql+psycopg://postgres:tmp@127.0.0.1:55439/erd
    (cd system/app/backend && ../.venv/bin/alembic upgrade head)
    system/app/.venv/bin/python -I report/assets/diagrams/data-model/dump_pg_schema.py
    docker stop df-erd-throwaway

The script only reads the catalog.
"""
import hashlib
import json
import os
from pathlib import Path
import re

import psycopg

HERE = Path(__file__).resolve().parent
TOPIC = next(p for p in HERE.parents if (p / 'data/README.md').exists())
BACKEND = TOPIC / 'system/app/backend'


def names(text):
    return [part.strip().strip('"') for part in text.split(',')]


def main():
    url = os.environ['DF_DATABASE_URL'].replace('postgresql+psycopg://', 'postgresql://')
    tables = {}
    with psycopg.connect(url) as conn:
        for table, column, kind, not_null in conn.execute(
                "select c.relname, a.attname, format_type(a.atttypid, a.atttypmod), a.attnotnull "
                "from pg_class c join pg_namespace n on n.oid = c.relnamespace "
                "join pg_attribute a on a.attrelid = c.oid "
                "where n.nspname = 'public' and c.relkind = 'r' and a.attnum > 0 and not a.attisdropped "
                "order by c.relname, a.attnum"):
            if table == 'alembic_version':
                continue
            spec = tables.setdefault(table, {'columns': [], 'pk': [], 'unique': [], 'fks': [],
                                             'checks': [], 'indexes': []})
            spec['columns'].append([column, kind, not_null])
        for table, kind, name, definition in conn.execute(
                "select conrelid::regclass::text, contype::text, conname::text, pg_get_constraintdef(oid) "
                "from pg_constraint where connamespace = 'public'::regnamespace "
                "order by conrelid::regclass::text, contype, conname"):
            if table not in tables:
                continue
            if kind == 'p':
                tables[table]['pk'] = names(re.search(r'\((.*)\)', definition).group(1))
            elif kind == 'u':
                tables[table]['unique'].append(
                    {'name': name, 'columns': names(re.search(r'\((.*)\)', definition).group(1))})
            elif kind == 'f':
                m = re.match(r'FOREIGN KEY \((.*?)\) REFERENCES (\w+)\((.*?)\)(?: ON DELETE (.*))?', definition)
                tables[table]['fks'].append({'name': name, 'columns': names(m[1]), 'target': m[2],
                                             'target_columns': names(m[3]), 'ondelete': m[4]})
            elif kind == 'c':
                tables[table]['checks'].append({'name': name, 'definition': definition})
        for table, name, definition in conn.execute(
                "select tablename::text, indexname::text, indexdef from pg_indexes "
                "where schemaname = 'public' order by tablename, indexname"):
            if table in tables:
                tables[table]['indexes'].append({'name': name, 'definition': definition})

    migrations = sorted((BACKEND / 'migrations/versions').glob('[0-9]*.py'))
    snapshot = {
        'source': 'PostgreSQL 16 (throwaway container) after `alembic upgrade head`; read from pg_catalog',
        'migrations': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in migrations},
        'orm_sha256': hashlib.sha256((BACKEND / 'db/models.py').read_bytes()).hexdigest(),
        'tables': tables,
    }
    (HERE / 'pg-schema.json').write_text(json.dumps(snapshot, indent=1) + '\n', encoding='utf-8')
    print(f"wrote pg-schema.json: {len(tables)} tables, "
          f"{sum(len(t['columns']) for t in tables.values())} columns, "
          f"{sum(len(t['fks']) for t in tables.values())} foreign keys, {len(migrations)} migrations")


if __name__ == '__main__':
    main()
