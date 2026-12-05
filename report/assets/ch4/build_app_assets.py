"""Generate the application tables, macros and diagrams from code and executed tests.

Inputs are the schema snapshot of dump_app_schema.py, the OpenAPI contract that the
service is tested against, and the recorded acceptance runs. Nothing is measured here.

Two releases are read. The first release (acceptance-2026-11-17, docker-validation-2026-11-17)
supplies the measurements that were not repeated later (response times, restart, clean install,
coverage). The system frozen on 30 Nov 2026 (acceptance-system-2026-11-30b, the final gate of
block D, with -30 for the security review and the sizing and public-profile results) supplies
the current schema, contract and test counts (plan-report 6.5, 6.10).
"""
import re
from pathlib import Path
import hashlib
import json

import yaml

HERE = Path(__file__).resolve().parent
TOPIC = next(p for p in HERE.parents if (p / 'data/README.md').exists())
APP = TOPIC / 'system/app'

SOURCES = {
    'schema': HERE / 'app-schema.json',
    'contract': HERE / 'contract-at-freeze.json',
    'contract_first': HERE / 'contract-at-acceptance.json',
    'acceptance': APP / 'acceptance-2026-11-17.json',
    'docker': APP / 'docker-validation-2026-11-17.json',
    'gate': APP / 'acceptance-system-2026-11-30b.json',
    'accounts_run': APP / 'acceptance-system-2026-12-02.json',
    'review': APP / 'acceptance-system-2026-11-30.json',
    'sizing': APP / 'tests/results/deploy-sizing-oracle-a1.json',
    'public': APP / 'tests/results/public-profile-local-2026-11-30.json',
    'params': APP / 'etl/params.yaml',
    'srs': TOPIC / 'system/srs.md',
}
for key, path in SOURCES.items():
    if not path.exists():
        raise SystemExit(f'missing source: {key} -> {path}')

S = json.loads(SOURCES['schema'].read_text(encoding='utf-8'))
A = json.loads(SOURCES['acceptance'].read_text(encoding='utf-8'))
D = json.loads(SOURCES['docker'].read_text(encoding='utf-8'))
# Frozen counts of the accepted contract; the live system/openapi.yaml keeps changing with plan-system.
CONTRACT = json.loads(SOURCES['contract'].read_text(encoding='utf-8'))
CONTRACT_FIRST = json.loads(SOURCES['contract_first'].read_text(encoding='utf-8'))
G = json.loads(SOURCES['gate'].read_text(encoding='utf-8'))
AR = json.loads(SOURCES['accounts_run'].read_text(encoding='utf-8'))  # runs of the accounts-mode standard stack
R = json.loads(SOURCES['review'].read_text(encoding='utf-8'))
Z = json.loads(SOURCES['sizing'].read_text(encoding='utf-8'))
PUB = json.loads(SOURCES['public'].read_text(encoding='utf-8'))
PARAMS = yaml.safe_load(SOURCES['params'].read_text(encoding='utf-8'))

# Chapter 4 enumerates the defects of the first acceptance record one by one; the generator stops if
# the record changes so that the sentence and the count cannot drift apart.
_defects = A['defects_found_and_fixed']
_n_defects = len(_defects)
for _needle in ('ClinVar date full scan', 'worker commit race', 'cross-site writes', 'model page horizontal scroll',
                'dialog focus', 'footprint hidden table', 'offset overflow', 'undeclared 400s'):
    assert sum(_needle in d for d in _defects) == 1, ('defect not listed exactly once', _needle)
assert _n_defects == 8, _n_defects

if A['status'] != 'development_not_gate_closure':
    raise SystemExit('refusing to build: acceptance record no longer says development_not_gate_closure')
for name, record in (('container', D), ('final gate', G), ('security review', R)):
    if record['scientific_status'] != 'development_not_gate_closure':
        raise SystemExit(f'refusing to build: {name} record no longer says development_not_gate_closure')
if not Z['scientific_status'].startswith('development_not_gate_closure'):
    raise SystemExit('refusing to build: sizing record no longer says development_not_gate_closure')
if 'not deployed' not in G['scope']:
    raise SystemExit('final gate no longer says "not deployed": the thesis text describes the public profile as not deployed')
# The schema snapshot follows the code on main. Migrations merged after the final gate are allowed
# only when they are named here with their evidence; they must not create tables (the prose counts
# tables by migration), and the gate's test counts are never reused for them. Decision of the author,
# 2 Dec 2026: the thesis states the current number of migrations and names the post-gate one.
POST_GATE = {
    '0013': 'insertion-order column seq on import_dataset, comparison and model_comparison '
            '(system/app/DEVIATIONS.md section 41, system/db-design.md section 10k); verified by the '
            'application test suites on 1 Dec 2026, not by an acceptance run',
}
MIGRATION_HEADS = [m['file'].split('_')[0] for m in S['migrations']]
if G['migration_head'] not in MIGRATION_HEADS:
    raise SystemExit(f"final gate head {G['migration_head']} is not in the schema snapshot")
AFTER_GATE = MIGRATION_HEADS[MIGRATION_HEADS.index(G['migration_head']) + 1:]
if AFTER_GATE != sorted(POST_GATE):
    raise SystemExit(f'migrations after the final gate {AFTER_GATE} differ from the declared post-gate list '
                     f'{sorted(POST_GATE)}; describe them in the thesis text before adding them here')
if any(m['creates'] for m in S['migrations'] if m['file'].split('_')[0] in POST_GATE):
    raise SystemExit('a post-gate migration creates tables; the table counts by migration in the text must change')

PROVENANCE = ('% Generated by build_app_assets.py\n'
              + ''.join(f'% {k}: {SOURCES[k].relative_to(TOPIC)} sha256 '
                        f'{hashlib.sha256(SOURCES[k].read_bytes()).hexdigest()}\n'
                        for k in SOURCES))

STATUS = dict(CONTRACT['x_implementation_status'])
if STATUS.get('planned', 0):
    raise SystemExit(f'contract snapshot still has planned operations: {STATUS}')
N_PATHS, N_OPERATIONS = CONTRACT['paths'], CONTRACT['operations']
if sum(STATUS.values()) != N_OPERATIONS:
    raise SystemExit('contract snapshot: status counts do not add up to the operation count')


def tex(value):
    return (str(value).replace('\\', '').replace('_', r'\_')
            .replace('{', r'\{').replace('}', r'\}').replace('&', r'\&'))


def table(name, headers, rows, spec=None, size=r'\small'):
    """Write a booktabs table. A spec without an X column becomes a plain tabular,
    which keeps wide numeric tables from overflowing the text block."""
    spec = spec or 'l' + 'r' * (len(headers) - 1)
    env = 'tabularx' if 'X' in spec else 'tabular'
    opening = (r'\begin{tabularx}{\textwidth}{' + spec + '}' if env == 'tabularx'
               else r'\begin{tabular}{' + spec + '}')
    body = [PROVENANCE, '{' + size + r'\setlength{\tabcolsep}{3pt}',
            '' if env == 'tabularx' else r'\makebox[\textwidth][c]{%',
            opening, r'\toprule', ' & '.join(headers) + r' \\', r'\midrule']
    body += [' & '.join(map(str, row)) + r' \\' for row in rows]
    body += [r'\bottomrule', r'\end{' + env + '}' + ('' if env == 'tabularx' else '}') + '}', '']
    (HERE / (name + '.tex')).write_text('\n'.join(body), encoding='utf-8')


# ------------------------------------------------- physical data model (PDM)
GROUPS = {
    'reference': ['data_source', 'etl_run', 'etl_input', 'protein', 'tile', 'measured_cell',
                  'clinvar_snapshot', 'clinvar_variant', 'feature_snapshot', 'uniprot_feature',
                  'feature_protein_excluded', 'model_version'],
    'workspace': ['project', 'analysis_job', 'job_item', 'analysis_run', 'analysis_cell',
                  'model_comparison'],
    'import': ['import_dataset', 'import_observation', 'comparison'],
    'account': ['app_user', 'user_session', 'email_token', 'email_outbox', 'audit_log',
                'user_quota', 'app_setting', 'project_member'],
    'service': ['prediction_run', 'prediction_cell', 'usage_daily', 'worker_heartbeat'],
}
SHORT = {'reference': 'Ref.', 'workspace': 'Work.', 'import': 'Imp.', 'account': 'Acc.',
         'service': 'Svc.'}
BY_NAME = {t['name']: t for t in S['tables']}
unplaced = sorted(set(BY_NAME) - {n for names in GROUPS.values() for n in names})
if unplaced:
    raise SystemExit(f'tables missing from the printed grouping: {unplaced}')

rows = []
for group, names in GROUPS.items():
    for name in names:
        t = BY_NAME[name]
        fks = ', '.join(sorted({fk['target'].split('.')[0] for fk in t['foreign_keys']})) or '--'
        cascade = sum(1 for fk in t['foreign_keys'] if fk['ondelete'] == 'CASCADE')
        rows.append([tex(name), SHORT[group], t['columns'],
                     tex('+'.join(t['primary_key'])).replace(r'\_', r'\_\allowbreak{}'),
                     len(t['foreign_keys']), f"{cascade}", len(t['unique']), t['checks'],
                     len(t['indexes']), t['created_in'].split('_')[0]])
table('tab-app-pdm',
      ['Table', 'Area', 'Col.', 'Primary key', 'FK', 'Casc.', 'Uq.', 'Ck.', 'Idx.', 'Mig.'],
      rows, spec=r'llr>{\raggedright\arraybackslash}p{4.3cm}rrrrrr', size=r'\footnotesize')

# ------------------------------------------------------------- API contract
# The operation counts feed the macros below; the surface itself is described in prose,
# so no table is generated for it.
if not N_OPERATIONS:
    raise SystemExit('the contract snapshot declares no operations')

# ------------------------------------------------------- executed test suite
# First release: kept for the figures that were not repeated (coverage, adapted-model parity).
T = A['tests']
DT = D['tests']
DPG = DT['backend_postgresql_in_dev_container']
DSQ = DT['backend_sqlite_in_dev_container']
DE2E = DT['e2e_real_backend']['prod_stack_web_8080']
# Frozen system, final gate of the account work.
GB, GF = G['backend'], G['frontend']
GE = G['e2e_real_copy_db_0012']


def pass_skip(d):
    return f"{d['passed']} passed, {d['skipped']} skipped" if d.get('skipped') else f"{d['passed']} passed"


rows = [
    [r'\multicolumn{3}{@{}l}{\textit{Application frozen for this thesis (final acceptance gate)}}'],
    ['Static checks', 'linters, type check, contract and generated client',
     f"clean ({G['static']['mypy_files']} type-checked modules)"],
    ['Backend', 'PostgreSQL~16, container, local mode', pass_skip(GB['docker_postgres_local'])],
    ['Backend', 'SQLite, container, local mode', pass_skip(GB['docker_sqlite_local'])],
    ['Backend', 'PostgreSQL~16, container, accounts mode', pass_skip(GB['docker_postgres_accounts'])],
    ['Backend', 'host, fast selection, local mode', pass_skip(GB['host_fast_local'])],
    ['Backend', 'host, fast selection, accounts mode', pass_skip(GB['host_fast_accounts'])],
    ['Contract', 'operations declared and implemented',
     f"{STATUS.get('baseline', 0)} baseline, {STATUS.get('implemented', 0)} added, "
     f"{STATUS.get('legacy', 0)} legacy, 0 planned"],
    ['Interface unit', 'both modes', f"{GF['vitest']['passed']} of {GF['vitest']['total']} passed"],
    ['Browser', 'mock interface, both modes, both themes',
     f"{GF['playwright_mock']['passed']} of {GF['playwright_mock']['total']} passed"],
    ['Browser, real backend', 'copy of the data, adapted model as default',
     pass_skip(GE['lora_d_default'])],
    ['Browser, real backend', 'copy of the data, ridge as default, two cores, 12~GB',
     f"{GE['npz_default_2core_12gb']['passed']} of {GE['npz_default_2core_12gb']['total']} passed"],
    [r'\midrule\multicolumn{3}{@{}l}{\textit{Standard local stack in the accounts mode (separate run)}}'],
    ['Backend', 'host, full suite, local mode', pass_skip(AR['backend']['host_local'])],
    ['Backend', 'host, full suite, accounts mode', pass_skip(AR['backend']['host_accounts'])],
    ['Browser, real backend', 'containers, accounts mode, test account, adapted model as default',
     pass_skip(AR['e2e_real_accounts_docker_0013']['run_2'])],
    [r'\midrule\multicolumn{3}{@{}l}{\textit{First release (not repeated later)}}'],
    ['Backend coverage', 'SQLite, host',
     f"{T['backend_sqlite']['coverage_percent']}\\% of lines ({T['backend_sqlite']['passed']} cases)"],
    ['Adapted-model parity', 'environment with PyTorch',
     f"{DT['lora_tests_with_torch_host_venv']['passed']} passed"],
]
# a one-element row is a spanning group heading; table() closes it like any other row
table('tab-app-tests', ['Suite', 'Configuration', 'Result'], rows,
      spec=r'>{\raggedright\arraybackslash}p{3.0cm}>{\raggedright\arraybackslash}X'
           r'>{\raggedright\arraybackslash}p{4.6cm}',
      size=r'\footnotesize')

# --------------------------------------------------------- non-functional
N = A['nonfunctional']
nf7 = N['NF-07']
rows = [
    ['NF-01', 'Single tile, server p95',
     f"{N['NF-01_single_tile_p95_ms']['typed']}~ms typed, "
     f"{N['NF-01_single_tile_p95_ms']['uniprot']}~ms stored",
     f"$\\le${N['NF-01_single_tile_p95_ms']['proposed']}~ms"],
    ['NF-02', r'Tile list of a 1\,028-residue protein, p95',
     f"{N['NF-02_tile_list_1028aa_p95_ms']['value']}~ms",
     f"$\\le${N['NF-02_tile_list_1028aa_p95_ms']['proposed']}~ms"],
    ['NF-03', 'API resident memory after loading',
     f"{N['NF-03_api_rss_mb_after_load']['value']}~MB",
     f"$\\le${N['NF-03_api_rss_mb_after_load']['proposed']}~MB"],
    ['NF-06', 'Click to rendered heatmap, p95, real backend',
     f"{N['NF-06_click_to_heatmap_real_p95_ms']['value']}~ms",
     f"$\\le${N['NF-06_click_to_heatmap_real_p95_ms']['proposed']}~ms"],
    ['NF-07', '100 peptides submitted as one job',
     f"{nf7['peptides_100_seconds']}~s", 'recorded'],
    ['NF-07', f"Whole protein {tex(nf7['protein']['uniprot_id'])}, "
              + f"{nf7['protein']['length']:,}".replace(",", r"\,") + f" residues, {nf7['protein']['tiles']} tiles",
     f"{nf7['protein']['total_seconds']}~s ({nf7['protein']['per_tile_ms']}~ms per tile)", 'recorded'],
    ['NF-07', f"Job manifest export, {nf7['protein']['export_csv_mb']}~MB",
     f"{nf7['protein']['export_csv_seconds']}~s", 'recorded'],
    ['NF-07', 'Cancellation acknowledged', f"{nf7['cancel_seconds']}~s", 'recorded'],
    ['NF-07', r'Import preview, 100\,000 rows',
     f"{nf7['import_100k_preview_seconds']}~s", 'recorded'],
    ['NF-07', 'Peak memory of API and worker',
     f"{nf7['peak_rss_mb_api_and_worker']}~MB", 'recorded'],
    ['DEP-01', 'Clean install into an empty directory',
     f"{A['deployment']['DEP-01']['total_seconds']}~s", 'pass'],
    ['DEP-02', 'Restart after both processes are killed',
     f"{A['deployment']['DEP-02']['restart_seconds']}~s to resume", 'pass'],
]
table('tab-app-nonfunctional', ['ID', 'Measurement', 'Observed', 'Proposed target'],
      rows, spec='lXll')

# --------------------------------------------------------------- macros
macros = {
    'AppTables': str(S['table_count']),
    'AppMigrations': str(len(S['migrations'])),
    'AppPaths': str(N_PATHS),
    'AppOperations': str(N_OPERATIONS),
    'AppBackendTests': str(T['backend_sqlite']['passed']),
    'AppBackendCoverage': str(T['backend_sqlite']['coverage_percent']),
    'AppPgTests': str(T['backend_postgresql']['passed']),
    'AppVitest': str(T['frontend_vitest']['passed']),
    'AppBrowserMock': str(T['e2e_mock']['passed']),
    'AppBrowserReal': str(T['e2e_real_backend']['full_run']['passed']),
    'AppTilePfive': f"{N['NF-01_single_tile_p95_ms']['typed']}",
    'AppHeatmapPfive': f"{N['NF-06_click_to_heatmap_real_p95_ms']['value']}",
    'AppProteinId': nf7['protein']['uniprot_id'],
    'AppProteinLen': f"{nf7['protein']['length']:,}".replace(",", r"\,"),
    'AppProteinTiles': str(nf7['protein']['tiles']),
    'AppProteinSeconds': f"{nf7['protein']['total_seconds']}",
    'AppRestartSeconds': f"{A['deployment']['DEP-02']['restart_seconds']}",
    'AppInstallSeconds': str(A['deployment']['DEP-01']['total_seconds']),
    'AppImportRows': r'100\,000',
    'AppImportSeconds': f"{nf7['import_100k_preview_seconds']}",
    'AppPeakMemory': f"{nf7['peak_rss_mb_api_and_worker']}",
    'AppOpsBaseline': str(STATUS.get('baseline', 0)),
    'AppOpsNew': str(STATUS.get('implemented', 0)),
    'AppOpsLegacy': str(STATUS.get('legacy', 0)),
    'AppDefects': str(_n_defects),
    'AppPeptidesSeconds': f"{nf7['peptides_100_seconds']}",
    'AppExportMb': f"{nf7['protein']['export_csv_mb']}",
    'AppExportSeconds': f"{nf7['protein']['export_csv_seconds']}",
    'AppDockerPgPassed': str(DPG['passed']),
    'AppDockerPgSkipped': str(DPG['skipped']),
    'AppDockerSqlitePassed': str(DSQ['passed']),
    'AppDockerSqliteSkipped': str(DSQ['skipped']),
    'AppDockerTotal': str(DSQ['passed'] + DSQ['skipped']),
    'AppDockerVitest': str(DT['frontend_vitest_host']['passed']),
    'AppDockerReal': str(DE2E['passed']),
    'AppLoraParityTests': str(DT['lora_tests_with_torch_host_venv']['passed']),
    'AppLoraLatMedian': f"{D['lora']['latency_p50_p95_ms_per_tile']['esm2-35m-lora-d-aa4fc2b7'][0] / 1000:.1f}",
    'AppLoraLatPfive': f"{D['lora']['latency_p50_p95_ms_per_tile']['esm2-35m-lora-d-aa4fc2b7'][1] / 1000:.1f}",
    'AppRidgeContainerPfive': f"{D['lora']['latency_p50_p95_ms_per_tile']['m3-ext4.0-platt-v1'][1]}",
    'AppLoraParityCuda': f"{D['lora']['cross_runtime_parity_cuda_to_cpu_max_abs']:.1e}",
    'AppImageNpzMb': f"{D['images_bytes']['degron-footprint/backend:0 (runtime, numpy only)'] / 1e6:.0f}",
    'AppImageLoraGb': f"{D['images_bytes']['degron-footprint/backend:1 (runtime, WITH_LORA=1)'] / 1e9:.2f}",
    'AppApiMemLora': f"{D['lora']['api_container_memory_after_lora_mib']}",
    'AppEtlSeconds': f"{D['etl_in_docker']['seconds']}",
    'AppModelId': PARAMS['model']['model_id'],
    'AppGateId': PARAMS['gate']['gate_model_id'],
    'AppLoraId': PARAMS['lora']['model_id'],
    'AppHost': 'AMD Ryzen 5 5500U, 12 logical cores, 7.4 GiB of memory, WSL2',
    'AppNode': A['versions']['node'],
    'AppPython': A['versions']['python'],
    'AppPostgres': A['versions']['postgres_image'].split()[0],
}

# ----------------------------------------- frozen system: schema, accounts, security, sizing
def span(text, prefix):
    """'AUTH-01..15' -> 15: the number of cases of a test group, read from the gate record."""
    m = re.fullmatch(prefix + r'-(\d+)\.\.(\d+)', text)
    if not m:
        raise SystemExit(f'unexpected test-id span: {text}')
    return int(m.group(2)) - int(m.group(1)) + 1


by_migration = {m['file'].split('_')[0]: len(m['creates']) for m in S['migrations']}
m = re.fullmatch(r'(\d+) routes x (\d+) actors', G['test_ids']['rbac_matrix'])
if not m:
    raise SystemExit('unexpected RBAC matrix description in the final gate')
matrix_routes, matrix_actors = m.groups()
fixed_review = R['security_review']['fixed_below_threshold']
fixed_e2e = R['security_review']['fixed_from_e2e']
if len(G['security_review']['fixed']) != len(fixed_review) + len(fixed_e2e):
    raise SystemExit('security findings of the two records disagree')
if R['security_review']['reported_at_threshold_8'] != 0:
    raise SystemExit('the security review reported findings at its own threshold; the thesis text says none')
ZL = Z['latency']
ridge_lat = ZL['m3-ext4.0-platt-v1 (npz)']
lora_lat = ZL['esm2-35m-lora-d-aa4fc2b7 (LoRA-D)']
peak_ridge = Z['peak_memory_mib']['with npz default, 51 npz tiles + full real e2e']
peak_lora = Z['peak_memory_mib']['with LoRA-D default, scoring 11 LoRA tiles']
m = re.search(r'(\d+) OCPU / (\d+) GB', Z['target'])
if not m:
    raise SystemExit('unexpected sizing target description')
size_cores, size_mem = m.groups()
if not Z['emulation']['not_measured'].startswith('ARM'):
    raise SystemExit('sizing record no longer says that ARM was not measured')
pc = PUB['checks']
for key, want in (('admin_refused_at_edge', True), ('lora_not_serving', True), ('guest_me', 401),
                  ('guest_typed_sequence', 401), ('runs_off', 404), ('cross_site_write_refused', True),
                  ('admin_users_via_internet_entry_with_session', 403), ('researcher_admin_via_loopback', 403),
                  ('token_not_in_logs', True), ('mail_not_logged_with_address', True)):
    if pc[key] != want:
        raise SystemExit(f'public-profile check {key} is {pc[key]!r}, the thesis text says {want!r}')
macros.update({
    'AppMigrationsGate': str(MIGRATION_HEADS.index(G['migration_head']) + 1),
    'AppPostGateMigration': ', '.join(AFTER_GATE),
    'AppTablesInitial': str(by_migration['0001']),
    'AppTablesWorkspace': str(by_migration['0002']),
    'AppTablesAccounts': str(by_migration['0012']),
    'AppTablesLater': str(S['table_count'] - by_migration['0001'] - by_migration['0002'] - by_migration['0012']),
    'AppFirstPaths': str(CONTRACT_FIRST['paths']),
    'AppFirstOperations': str(CONTRACT_FIRST['operations']),
    'AppCurPgLocalPassed': str(GB['docker_postgres_local']['passed']),
    'AppCurPgLocalSkipped': str(GB['docker_postgres_local']['skipped']),
    'AppCurSqliteLocalPassed': str(GB['docker_sqlite_local']['passed']),
    'AppCurSqliteLocalSkipped': str(GB['docker_sqlite_local']['skipped']),
    'AppCurPgAccountsPassed': str(GB['docker_postgres_accounts']['passed']),
    'AppCurPgAccountsSkipped': str(GB['docker_postgres_accounts']['skipped']),
    'AppCurHostAccountsSkipped': str(GB['host_fast_accounts']['skipped']),
    'AppCurVitest': str(GF['vitest']['passed']),
    'AppCurBrowserMock': str(GF['playwright_mock']['passed']),
    'AppCurRealLoraPassed': str(GE['lora_d_default']['passed']),
    'AppCurRealLoraSkipped': str(GE['lora_d_default']['skipped']),
    'AppCurRealRidgePassed': str(GE['npz_default_2core_12gb']['passed']),
    'AppAuthCases': str(span(G['test_ids']['auth'], 'AUTH')),
    'AppRbacCases': str(span(G['test_ids']['rbac'], 'RBAC')),
    'AppMatrixRoutes': matrix_routes,
    'AppMatrixActors': matrix_actors,
    'AppSecFixedReview': str(len(fixed_review)),
    'AppSecFixedEtoE': str(len(fixed_e2e)),
    'AppSecFixedTotal': str(len(G['security_review']['fixed'])),
    'AppSizeCores': size_cores,
    'AppSizeMemGb': size_mem,
    'AppSizeRidgePfive': f"{ridge_lat['p95_ms']}",
    'AppSizeLoraPfive': f"{lora_lat['p95_ms'] / 1000:.1f}",
    'AppSizeApiMemRidge': str(peak_ridge['api']),
    'AppSizeApiMemLora': str(peak_lora['api']),
    'AppSizeWorkerMem': str(max(peak_ridge['worker'], peak_lora['worker'])),
    'AppSizeDbMem': str(max(peak_ridge['db'], peak_lora['db'])),
    'AppSizeDbVolume': Z['data']['postgres_volume_bytes_human'].replace('G', '~GB'),
    'AppSizeImageNoTorch': Z['images']['degron-footprint/backend:0 (no torch; npz only)'].replace('MB', '~MB'),
})
# ---------------------------------------------------------------- use case traceability (A-9)
# Each active functional requirement in the SRS names the use cases it serves and the test cases
# that verify it; this table only regroups that mapping per use case. Retired requirements are
# skipped. The table states which cases are specified, not a per-case result: the suite results are
# those of tab-app-tests.
def compress_ids(ids):
    """AUTH-01, AUTH-02, AUTH-03 -> AUTH-01--03; keeps IDs that are already ranges."""
    groups, other = {}, []
    for item in ids:
        m = re.fullmatch(r'([A-Z][A-Z0-9]*)-(\d+)', item)
        if m:
            groups.setdefault(m.group(1), set()).add(int(m.group(2)))
        else:
            other.append(item.replace('…', '--'))
    parts = []
    for prefix in sorted(groups):
        nums = sorted(groups[prefix])
        runs, start, prev = [], nums[0], nums[0]
        for n in nums[1:] + [None]:
            if n is not None and n == prev + 1:
                prev = n
                continue
            runs.append(f'{start:02d}' if start == prev else f'{start:02d}--{prev:02d}')
            if n is not None:
                start = prev = n
        parts.append(prefix + '-' + ', '.join(runs))
    return '; '.join(parts + sorted(set(other)))


srs = SOURCES['srs'].read_text(encoding='utf-8')
uc_names = {int(m.group(1)): m.group(2).split('·')[0].strip()
            for m in re.finditer(r'^### UC-(\d+) (.+)$', srs, re.M)}
trace = {k: [set(), set()] for k in uc_names}
for line in srs.splitlines():
    if not line.startswith('| FR-'):
        continue
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    fr, ucs, priority, verify = cells[0], cells[2], cells[3], cells[4]
    if 'retired' in priority.lower():
        continue
    for uc in re.findall(r'\d+', ucs):
        trace[int(uc)][0].add(fr)
        trace[int(uc)][1].update(t.strip() for t in re.split(r'[,;]', verify) if t.strip())
# Chapter 1 prints each use case name twice (table caption and the name row); both must be the SRS
# name, which is also the name in the traceability table below, so the three places cannot drift.
CH1 = (HERE.parents[1] / 'chapters/01-problem-description.tex').read_text(encoding='utf-8')
ch1_names = {int(uc): name for name, uc in re.findall(r'\\ucname\{([^}]*)\}\{UC-(\d+)\}', CH1)}
ch1_captions = re.findall(r'\\begin\{usecasespec\}\{([^}]*)\}\{[^}]*\}\s*\\ucname\{[^}]*\}\{UC-(\d+)\}', CH1)
if sorted(ch1_names) != sorted(uc_names) or len(ch1_captions) != len(uc_names):
    raise SystemExit(f'Chapter 1 specifies use cases {sorted(ch1_names)}, the SRS lists {sorted(uc_names)}')
drift = [f'UC-{int(uc):02d}: caption "{cap}" / name "{ch1_names[int(uc)]}" vs SRS "{uc_names[int(uc)]}"'
         for cap, uc in ch1_captions if cap != uc_names[int(uc)] or ch1_names[int(uc)] != uc_names[int(uc)]]
if drift:
    raise SystemExit('use case names in Chapter 1 differ from the SRS:\n' + '\n'.join(drift))
missing = [k for k, (frs, tests) in trace.items() if not frs or not tests]
if missing:
    raise SystemExit(f'use cases without a requirement or a verifying case: {missing}')
# The use case diagrams carry the SRS names as well. The overall diagram draws every use case once;
# the four package diagrams draw each use case once as a member (solid ellipse) and may repeat the
# ones of other packages as dashed ellipses, so a renamed or forgotten use case stops the build.
FIG = HERE.parents[1] / 'assets/figures'
DIAGRAMS = ['app-usecases-predict', 'app-usecases-evidence', 'app-usecases-accounts', 'app-usecases-operate']


def diagram_nodes(name):
    text = (FIG / f'{name}.tex').read_text(encoding='utf-8')
    found = re.findall(r'\\node\[(ucnode|ucforeign)[^\]]*\]\s*\(\w+\)\s*at\s*\([^)]*\)\s*\{UC-(\d+) ([^}]*)\}', text)
    return [(kind, int(uc), re.sub(r'\s+', ' ', label.replace('\\\\', ' ')).strip()) for kind, uc, label in found]


members = []
for fig in ['app-usecases'] + DIAGRAMS:
    for kind, uc, label in diagram_nodes(fig):
        if uc not in uc_names or label != uc_names[uc]:
            raise SystemExit(f'{fig}: UC-{uc:02d} is labelled "{label}", the SRS name is "{uc_names.get(uc)}"')
        if kind == 'ucnode':
            members.append((fig, uc))
overall = sorted(uc for fig, uc in members if fig == 'app-usecases')
package_members = sorted(uc for fig, uc in members if fig != 'app-usecases')
if overall != sorted(uc_names) or package_members != sorted(uc_names):
    raise SystemExit(f'use case diagrams do not draw every use case exactly once: overall {overall}, packages {package_members}')
# Dedicated suites that executed the case groups beyond the numerical checks. Cases of the other
# groups (API, UT, UX, E2E, ...) ran in the backend, interface and browser suites of tab-app-tests.
SUITE_OF_GROUP = {
    'DOM': 'gate and overlay tests', 'ANN': 'gate and overlay tests',
    'BATCH': 'job tests', 'IMP': 'import tests', 'HIST': 'workspace tests',
    'AUTH': 'account tests', 'RBAC': 'access tests',
}


def suites_of(tests):
    seen = []
    for item in sorted(tests):
        group = re.match(r'[A-Z0-9]+(?=-)', item)
        suite = SUITE_OF_GROUP.get(group.group(0)) if group else None
        if suite and suite not in seen:
            seen.append(suite)
    return '; '.join(seen) if seen else '---'


lines = [PROVENANCE, r'\begingroup\small\setlength{\tabcolsep}{4pt}',
         r'\begin{longtable}{@{}P{3.9cm}rP{5.8cm}P{3.5cm}@{}}',
         r'\caption[Traceability from use cases to requirements, test cases and suites]{Traceability from use cases to requirements, test cases and suites. Each active functional requirement names the use cases it serves and the cases that verify it; the table regroups that mapping. The last column names the dedicated suite that executed a case group; cases of the other groups ran in the backend, interface and browser suites of Table~\ref{tab:app-tests}, which gives their results.}\label{tab:app-trace}\\',
         r'\toprule Use case & FR & Verifying test cases & Dedicated suites \\ \midrule\endfirsthead',
         r'\caption[]{Traceability from use cases to requirements, test cases and suites (continued)}\\',
         r'\toprule Use case & FR & Verifying test cases & Dedicated suites \\ \midrule\endhead',
         r'\midrule\multicolumn{4}{r}{Continued on next page}\endfoot', r'\bottomrule\endlastfoot']
for k in sorted(trace):
    frs, tests = trace[k]
    lines.append(f'UC-{k:02d} {tex(uc_names[k])} & {len(frs)} & {compress_ids(tests)} & {suites_of(tests)}' + r' \\')
lines.append(r'\midrule')
lines.append(r'Non-functional and deployment requirements & --- & NF-07; DEP-01--02; SEC-07; PUB-01 & resource runs; configuration and source tests \\')
lines += [r'\end{longtable}\endgroup', '']
(HERE / 'tab-app-trace.tex').write_text('\n'.join(lines), encoding='utf-8')

out = [PROVENANCE] + [r'\newcommand{\n' + k + '}{' + v + '}' for k, v in macros.items()] + ['']
(HERE / 'app-numbers.tex').write_text('\n'.join(out), encoding='utf-8')

print(f"wrote app-numbers.tex and 3 tables: {S['table_count']} tables, "
      f"{N_PATHS} paths, {N_OPERATIONS} operations, {len(S['migrations'])} migrations "
      f"(system frozen for the thesis; after its final gate: {', '.join(AFTER_GATE) or 'none'})")
