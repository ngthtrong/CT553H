#!/usr/bin/env python3
"""Build the CDM, LDM and PDM of the application from pg-schema.json.

pg-schema.json was read from a PostgreSQL 16 database migrated to head, so tables,
columns, types, keys and foreign keys are not typed by hand. The hand-written part
is the conceptual naming, the verbs and the grid of each figure.

Run from the repository root with an interpreter that has Pillow:

    python3 report/assets/diagrams/data-model/build_models.py            # write JSON, draw all
    python3 report/assets/diagrams/data-model/build_models.py --optimize NAME ...

The drawing itself is done by the cdm-ldm-pdm skill (.claude/skills/cdm-ldm-pdm),
which is imported unchanged; only its in-image legend is switched off.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / 'CLAUDE.md').exists())
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / '.claude/skills/cdm-ldm-pdm/scripts'))
import draw_model  # noqa: E402

SCHEMA = json.loads((HERE / 'pg-schema.json').read_text(encoding='utf-8'))
TABLES = SCHEMA['tables']
SOURCE = ('report/assets/diagrams/data-model/pg-schema.json: PostgreSQL 16 after alembic upgrade head, '
          'migrations 0001-0013')

# table -> conceptual / logical name
NAME = {
    'data_source': 'Data source', 'etl_run': 'Load run', 'etl_input': 'Load input',
    'protein': 'Protein', 'tile': 'Tile', 'measured_cell': 'Measured effect',
    'model_version': 'Model version', 'clinvar_snapshot': 'ClinVar release',
    'clinvar_variant': 'Clinical variant', 'feature_snapshot': 'Feature release',
    'uniprot_feature': 'Sequence feature', 'feature_protein_excluded': 'Excluded protein',
    'project': 'Project', 'analysis_job': 'Analysis job', 'job_item': 'Job item',
    'analysis_run': 'Analysis', 'analysis_cell': 'Predicted effect',
    'model_comparison': 'Model comparison', 'import_dataset': 'Imported dataset',
    'import_observation': 'Observation', 'comparison': 'Measurement comparison',
    'app_user': 'User account', 'user_session': 'Session', 'email_token': 'E-mail link',
    'email_outbox': 'Outbox message', 'audit_log': 'Audit event', 'user_quota': 'Quota override',
    'app_setting': 'Instance setting', 'project_member': 'Membership',
}
# kept out of the CDM and LDM: operational tables that hold no business concept of the design
OPERATIONAL_TABLES = ['prediction_run', 'prediction_cell', 'usage_daily', 'worker_heartbeat']
# kept out of the LDM: queue, ordering and storage columns
OPERATIONAL_COLUMNS = {
    'model_version': ['weights_path'],
    'analysis_job': ['priority', 'seq'],
    'job_item': ['lease_owner', 'lease_expires_at', 'attempts', 'duration_ms'],
    'analysis_run': ['seq'],
    'model_comparison': ['seq'],
    'import_dataset': ['file_path', 'seq'],
    'comparison': ['seq'],
    'email_outbox': ['attempts', 'last_error'],
}
# integrity device, implied in the logical model by the relationship through Job item
LOGICAL_SKIPPED_FKS = [('analysis_run', ('project_id', 'job_id'))]

# business keys shown in the LDM; the (project_id, ...) unique constraints only carry composite
# foreign keys and stay in the physical model
ALTERNATE_KEYS = {
    'app_user': [['email']],
    'tile': [['uniprot_acc', 'tile_index']],
    'job_item': [['job_id', 'ordinal']],
    'analysis_run': [['job_id', 'item_id']],
    'import_dataset': [['project_id', 'name', 'revision']],
    'import_observation': [['dataset_id', 'wt_sequence', 'position', 'mut_aa', 'replicate_id']],
}
# (child table, fk columns) -> (verb, read from the parent)
VERB = {
    ('etl_input', ('etl_run_id',)): 'reads',
    ('etl_input', ('source_id',)): 'is read as',
    ('protein', ('source_id',)): 'provides',
    ('tile', ('uniprot_acc',)): 'is cut into',
    ('tile', ('source_id',)): 'provides',
    ('tile', ('psi_wt_predicted_by',)): 'labels domain of',
    ('measured_cell', ('tile_id',)): 'has',
    ('measured_cell', ('source_id',)): 'provides',
    ('clinvar_snapshot', ('source_id',)): 'provides',
    ('clinvar_variant', ('snapshot_id',)): 'lists',
    ('clinvar_variant', ('uniprot_acc',)): 'carries',
    ('clinvar_variant', ('source_id',)): 'provides',
    ('feature_snapshot', ('source_id',)): 'provides',
    ('uniprot_feature', ('snapshot_id',)): 'lists',
    ('uniprot_feature', ('uniprot_acc',)): 'carries',
    ('uniprot_feature', ('source_id',)): 'provides',
    ('feature_protein_excluded', ('snapshot_id',)): 'excludes',
    ('feature_protein_excluded', ('uniprot_acc',)): 'is excluded as',
    ('analysis_job', ('project_id',)): 'owns',
    ('analysis_job', ('model_id',)): 'scores',
    ('analysis_job', ('gate_model_id',)): 'gates',
    ('analysis_job', ('submitted_by',)): 'submits',
    ('job_item', ('job_id',)): 'consists of',
    ('analysis_run', ('job_id', 'item_id')): 'produces',
    ('analysis_run', ('project_id',)): 'keeps',
    ('analysis_run', ('model_id',)): 'scores',
    ('analysis_cell', ('analysis_id',)): 'has',
    ('model_comparison', ('project_id',)): 'keeps',
    ('model_comparison', ('project_id', 'analysis_a')): 'side A of',
    ('model_comparison', ('project_id', 'analysis_b')): 'side B of',
    ('import_dataset', ('project_id',)): 'owns',
    ('import_observation', ('dataset_id',)): 'contains',
    ('comparison', ('project_id',)): 'keeps',
    ('comparison', ('project_id', 'analysis_id')): 'predicts for',
    ('comparison', ('project_id', 'dataset_id')): 'measures for',
    ('project', ('owner_id',)): 'owns',
    ('user_session', ('user_id',)): 'opens',
    ('email_token', ('user_id',)): 'receives',
    ('user_quota', ('user_id',)): 'is limited by',
    ('project_member', ('project_id',)): 'has',
    ('project_member', ('user_id',)): 'holds',
    ('project_member', ('invited_by',)): 'invites',
}


def foreign_keys():
    """Every foreign-key constraint with its cardinalities derived from the schema."""
    out = []
    for child, table in TABLES.items():
        not_null = {c for c, _, nn in table['columns'] if nn}
        keys = [set(table['pk'])] + [set(u['columns']) for u in table['unique']]
        for fk in table['fks']:
            cols = tuple(fk['columns'])
            out.append({
                'child': child, 'parent': fk['target'], 'columns': cols,
                'parent_card': '1' if set(cols) <= not_null else '0..1',
                'child_card': '0..1' if any(k <= set(cols) for k in keys) else '0..N',
                'ident': set(cols) <= set(table['pk']),
                'ondelete': fk['ondelete'],
            })
    return out


FKS = foreign_keys()
for _table, _keys in ALTERNATE_KEYS.items():
    for _key in _keys:
        assert any(u['columns'] == _key for u in TABLES[_table]['unique']), (_table, _key)


def physical_type(sql):
    return (sql.replace('timestamp with time zone', 'timestamptz')
            .replace('character varying', 'varchar').replace('character', 'char'))


def logical_type(table, column, sql):
    pk = TABLES[table]['pk']
    is_fk = any(column in fk['columns'] for fk in TABLES[table]['fks'])
    if is_fk or column.endswith('_id') or column in ('uniprot_acc', 'parent_analysis_id') or (
            column in pk and column in ('owner', 'key', 'session_id_hash', 'token_hash')):
        return 'identifier'
    return {'text': 'text', 'integer': 'integer', 'bigint': 'integer', 'double precision': 'number',
            'boolean': 'boolean', 'date': 'date', 'timestamp with time zone': 'timestamp',
            'json': 'document'}.get(sql, 'text')


def unique_marks(table):
    marks = {}
    for i, unique in enumerate(TABLES[table]['unique'], 1):
        tag = f'U{i}' if len(TABLES[table]['unique']) > 1 else 'U'
        for column in unique['columns']:
            marks.setdefault(column, []).append(tag)
    return marks


def entity(table, layer, drawn_fk_columns):
    spec = TABLES[table]
    fk_cols = {c for fk in spec['fks'] for c in fk['columns']}
    uniques = unique_marks(table)
    attrs = []
    for column, sql, not_null in spec['columns']:
        if layer == 'LDM' and column in OPERATIONAL_COLUMNS.get(table, []):
            continue
        marks = []
        if column in fk_cols:
            # a foreign key without a line in this figure names its target instead
            if column in drawn_fk_columns:
                marks.append('FK')
            else:
                target = next(fk['target'] for fk in spec['fks'] if column in fk['columns'])
                marks.append('FK ' + (NAME[target] if layer == 'LDM' else target))
        if layer == 'PDM':
            marks += uniques.get(column, [])
        elif any(column in key for key in ALTERNATE_KEYS.get(table, [])):
            marks.append('AK')
        label = column.replace('_', ' ') if layer == 'LDM' else column
        if marks:
            label += ' [' + ', '.join(marks) + ']'
        kind = logical_type(table, column, sql) if layer == 'LDM' else physical_type(sql)
        attrs.append([column in spec['pk'], label, kind, not not_null])
    if layer == 'LDM':  # identifier first; the physical model keeps the column order of the database
        attrs.sort(key=lambda a: not a[0])
    return {'name': NAME[table] if layer == 'LDM' else table, 'attrs': attrs}


def module(layer, title, full, context, grid, **extra):
    """One LDM or PDM figure: `full` tables with attributes, `context` tables as name boxes."""
    shown = (lambda t: NAME[t]) if layer == 'LDM' else (lambda t: t)
    unlined = set(extra.pop('unlined', []))
    relations, drawn = [], {}
    for fk in FKS:
        child, parent = fk['child'], fk['parent']
        if child not in full or parent not in full + context:
            continue
        if layer == 'LDM' and (child, fk['columns']) in LOGICAL_SKIPPED_FKS:
            continue
        if (child, fk['columns']) in unlined:
            continue
        label = (VERB[child, fk['columns']] if layer == 'LDM'
                 else ', '.join(fk['columns']))
        rel = {'a': shown(parent), 'b': shown(child), 'label': label,
               'ca': fk['parent_card'], 'cb': fk['child_card'], 'ident': fk['ident']}
        sides = extra.get('sides', {}).get((child, fk['columns']))
        if sides:
            rel['sides'] = sides
        relations.append(rel)
        drawn.setdefault(child, set()).update(fk['columns'])
    extra.pop('sides', None)
    entities = [entity(t, layer, drawn.get(t, set())) for t in full]
    entities += [{'name': shown(t), 'context': True} for t in context]
    return {
        'layer': layer, 'title': title, 'source': SOURCE, 'entities': entities,
        'relations': relations,
        'grid': [[shown(c) if c else None for c in row] for row in grid],
        **extra,
    }


# --------------------------------------------------------------------------- figure definitions

MODULES = {
    # key: (title, full tables, context tables, grid)
    'provenance': (
        'data sources, loads and proteins',
        ['data_source', 'etl_run', 'etl_input', 'protein'], [],
        [['etl_run', 'etl_input'],
         ['protein', 'data_source']]),
    'tiles': (
        'tiles, measured effects and model versions',
        ['tile', 'measured_cell', 'model_version'], ['protein'],
        [['protein', 'tile'],
         ['model_version', 'measured_cell']]),
    'annotation': (
        'annotation releases',
        ['clinvar_snapshot', 'clinvar_variant', 'feature_snapshot', 'uniprot_feature',
         'feature_protein_excluded'],
        ['data_source', 'protein'],
        [['clinvar_snapshot', 'data_source', 'uniprot_feature'],
         ['clinvar_variant', None, 'feature_snapshot'],
         [None, 'protein', 'feature_protein_excluded']]),
    'workspace': (
        'projects, jobs and analyses',
        ['project', 'analysis_job', 'job_item', 'analysis_run', 'analysis_cell', 'model_comparison'], [],
        [['project', 'model_comparison'],
         ['analysis_job', 'analysis_run'],
         ['job_item', 'analysis_cell']]),
    'imported': (
        'imported measurements and comparisons',
        ['import_dataset', 'import_observation', 'comparison'], ['project', 'analysis_run'],
        [['project', 'analysis_run'],
         ['import_dataset', 'comparison'],
         ['import_observation', None]]),
    'accounts': (
        'accounts and access',
        ['app_user', 'user_session', 'email_token', 'user_quota', 'project_member', 'email_outbox',
         'audit_log', 'app_setting'],
        ['project'],
        [['user_session', 'email_token', 'user_quota'],
         [None, 'app_user', 'audit_log'],
         ['project', 'project_member', 'email_outbox'],
         [None, None, 'app_setting']]),
    'service': (
        'temporary runs and operations',
        ['prediction_run', 'prediction_cell', 'usage_daily', 'worker_heartbeat'], ['tile', 'model_version'],
        [['tile', 'prediction_run', 'prediction_cell'],
         ['model_version', 'usage_daily', 'worker_heartbeat']]),
}
# project and analysis_job also point at app_user; project.owner_id is drawn with the accounts.
EXTRA_CONTEXT_FK = {'accounts': [('project', ('owner_id',)), ('analysis_job', ('submitted_by',))]}


def notes(layer, key):
    base = []
    if layer == 'LDM':
        base.append('AK = part of an alternate key. Logical attributes only: queue, ordering and storage '
                    'columns are left to the physical model.')
    else:
        base.append('U, U1, U2 = member of a unique constraint. CHECK constraints and indexes are not drawn.')
        base.append('ON DELETE: see pg-schema.json.')
    if key == 'accounts':
        base.append('audit_log keeps identifiers without a foreign key.' if layer == 'PDM'
                    else 'An audit event keeps identifiers without a reference, so it outlives the account.')
    if key == 'workspace':
        base.append('parent_analysis_id is a lineage pointer without a foreign key.' if layer == 'PDM'
                    else 'The parent analysis is a lineage pointer without a referential rule.')
    return ' '.join(base)


def build_modules():
    specs = {}
    for layer in ('LDM', 'PDM'):
        for key, (title, full, context, grid) in MODULES.items():
            if layer == 'LDM' and key == 'service':
                continue
            spec = module(layer, f'{layer}: {title}', list(full), list(context), grid,
                          colgap=SPACING.get((layer, key), (128, 88))[0],
                          rowgap=SPACING.get((layer, key), (128, 88))[1],
                          note=notes(layer, key))
            # relations whose child is only a context box here (it is defined in another figure)
            for child, cols in EXTRA_CONTEXT_FK.get(key, []):
                shown = (lambda t: NAME[t]) if layer == 'LDM' else (lambda t: t)
                if child not in context and child not in full:
                    spec['entities'].append({'name': shown(child), 'context': True})
                    spec['grid'][-1][0] = shown(child)
                fk = next(f for f in FKS if f['child'] == child and f['columns'] == cols)
                spec['relations'].append({
                    'a': shown(fk['parent']), 'b': shown(child),
                    'label': VERB[child, cols] if layer == 'LDM' else ', '.join(cols),
                    'ca': fk['parent_card'], 'cb': fk['child_card'], 'ident': fk['ident']})
            specs[f'{layer.lower()}-{key}'] = spec
    return specs


# (column gap, row gap) per figure: the passing pair that prints the largest text
SPACING: dict = {
    ('LDM', 'provenance'): (112, 80), ('PDM', 'provenance'): (112, 80),
    ('LDM', 'tiles'): (80, 80), ('PDM', 'tiles'): (80, 80),
    ('LDM', 'annotation'): (112, 80), ('PDM', 'annotation'): (112, 80),
    ('LDM', 'workspace'): (144, 80), ('PDM', 'workspace'): (144, 80),
    ('LDM', 'imported'): (144, 80), ('PDM', 'imported'): (176, 80),
    ('LDM', 'accounts'): (80, 80), ('PDM', 'accounts'): (112, 80),
    ('PDM', 'service'): (112, 64),
}

# --------------------------------------------------------------------------- conceptual model

REF = {'color': '#7F7F7F', 'fill': '#E6E6E6'}
WORK = {'color': '#0057B8', 'fill': '#DCE6F2'}
IMP = {'color': '#D55E00', 'fill': '#FCEBD0'}
ACC = {'color': '#9B2D9B', 'fill': '#EBDDF1'}

CDM_GROUPS = [
    (REF, ['data_source', 'etl_run', 'protein', 'tile', 'measured_cell', 'model_version',
           'clinvar_snapshot', 'clinvar_variant', 'feature_snapshot', 'uniprot_feature']),
    (WORK, ['project', 'analysis_job', 'job_item', 'analysis_run', 'analysis_cell', 'model_comparison']),
    (IMP, ['import_dataset', 'import_observation', 'comparison']),
    (ACC, ['app_user', 'user_session', 'email_token', 'user_quota', 'project_member', 'email_outbox',
           'audit_log', 'app_setting']),
]
# resolved into many-to-many relationships at the conceptual level
CDM_ASSOCIATIVE = [
    ('etl_run', 'data_source', 'reads'),
    ('feature_snapshot', 'protein', 'excludes'),
]
# provenance shown as a tag instead of one more line to Data source
CDM_SOURCE_TAG = ['tile', 'measured_cell', 'clinvar_variant', 'uniprot_feature']
CDM_GRID = [
    ['clinvar_snapshot', 'clinvar_variant', None, 'user_session', 'email_token', 'user_quota'],
    ['etl_run', 'data_source', 'protein', None, 'app_user', 'audit_log'],
    ['feature_snapshot', 'uniprot_feature', 'tile', 'project_member', 'project', 'email_outbox'],
    [None, 'measured_cell', 'model_version', 'analysis_job', 'import_dataset', 'import_observation'],
    [None, None, 'job_item', 'analysis_run', 'comparison', 'app_setting'],
    [None, None, 'analysis_cell', 'model_comparison', None, None],
]


def build_cdm():
    names = [t for _, group in CDM_GROUPS for t in group]
    entities = []
    for style, group in CDM_GROUPS:
        for t in group:
            item = {'name': NAME[t], 'compact': True, **style}
            if t in CDM_SOURCE_TAG:
                item['tags'] = ['S']
            entities.append(item)
    relations = []
    for fk in FKS:
        child, parent = fk['child'], fk['parent']
        if child not in names or parent not in names:
            continue
        if (child, fk['columns']) in LOGICAL_SKIPPED_FKS:
            continue
        if parent == 'data_source' and child in CDM_SOURCE_TAG:
            continue
        # ownership of comparisons by a project follows from their two sides
        if child in ('comparison', 'model_comparison') and fk['columns'] == ('project_id',):
            continue
        relations.append({'a': NAME[parent], 'b': NAME[child], 'label': VERB[child, fk['columns']],
                          'ca': fk['parent_card'], 'cb': fk['child_card']})
    for a, b, label in CDM_ASSOCIATIVE:
        relations.append({'a': NAME[a], 'b': NAME[b], 'label': label, 'ca': '0..N', 'cb': '0..N'})
    return {
        'layer': 'CDM', 'title': 'CDM: whole application', 'source': SOURCE,
        'entities': entities, 'relations': relations,
        'grid': [[NAME[c] if c else None for c in row] for row in CDM_GRID],
        'colgap': 112, 'rowgap': 96,
        'note': ('Grey: shared reference data. Blue: project work. Orange: imported measurements. '
                 'Purple: accounts. Tag S: the item also records the Data source it came from. '
                 'Audit event, Outbox message and Instance setting hold no reference to other concepts.'),
    }


# --------------------------------------------------------------------------- rendering

def crop_png(path, pad=24):
    """Cut the white margin of the PNG, so the figure prints its text as large as the page allows."""
    from PIL import Image, ImageChops
    with Image.open(path) as image:
        rgb = image.convert('RGB')
    box = ImageChops.difference(rgb, Image.new('RGB', rgb.size, 'white')).getbbox()
    rgb.crop((max(box[0] - pad, 0), max(box[1] - pad, 0),
              min(box[2] + pad, rgb.width), min(box[3] + pad, rgb.height))).save(path, dpi=(300, 300))


def no_legend(spec):
    """The figures are inserted in the thesis, where the captions and the section text carry the
    notation; the 'note' of each model stays in its JSON as the record of what the figure leaves out."""
    return ''


def main(argv):
    optimise = '--optimize' in argv
    wanted = [a for a in argv if not a.startswith('--')]
    specs = {'cdm': build_cdm(), **build_modules()}
    draw_model.legend = no_legend
    failed = []
    for key, spec in specs.items():
        if wanted and key not in wanted:
            continue
        model = HERE / f'{key}.json'
        model.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        args = ['draw_model.py', str(model), '--out', str(HERE / key)]
        layout = HERE / f'{key}.layout.json'
        if optimise:
            args.append('--optimize')
        elif '--saved-layout' in argv and layout.exists():
            args += ['--layout', str(layout)]
        sys.argv = args
        print(f'===== {key}', flush=True)
        # the conceptual figure is wide and printed rotated, so its names need larger type
        draw_model.erd.FS_T, draw_model.erd.FS_L, draw_model.erd.FS_TAG = (
            (18, 15, 12) if key == 'cdm' else (11.5, 10.5, 9))
        if draw_model.main() != 0:
            failed.append(key)
        else:
            crop_png(HERE / f'{key}.png')
    print('FAILED:', failed if failed else 'none')
    return 1 if failed else 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
