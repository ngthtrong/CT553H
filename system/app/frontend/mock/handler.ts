/**
 * Mock of the Degron Footprint API, written from openapi.yaml and api-spec.md.
 *
 * ALL NUMBERS HERE ARE SYNTHETIC FIXTURES for developing the interface. They are not model output.
 * The model id, evidence label and card say so on screen, so a mock result cannot pass for a real one.
 * The real service is the FastAPI backend; this file only lets the interface run and be tested without it.
 * The workspace operations (projects, analyses, jobs, datasets, comparisons) live in ./workspace.ts.
 */
import { handleAccounts, resetAccounts } from './accounts';
import { handleWorkspace, resetWorkspace } from './workspace';

export interface MockResponse {
  status: number;
  headers: Record<string, string>;
  body: string;
}

const AA = 'ACDEFGHIKLMNPQRSTVWY';
const MODEL_ID = 'mock-m3-ext4.0-platt-v1';
// A second serving effect model (slow, like LoRA-D) and one that does not serve (plan-system 1.1). Synthetic.
export const MOCK_SLOW_MODEL_ID = 'mock-esm2-lora-d';
const MOCK_RETIRED_MODEL_ID = 'mock-retired-v0';
const MODEL_KIND: Record<string, string> = { [MODEL_ID]: 'ridge_platt', [MOCK_SLOW_MODEL_ID]: 'torch_lora' };
const REAL_TILE = 'DIMFLVDSSGSIGPENFSKMKTFMKNLV'; // A6NMZ7 tile 28, UniProt 2026_03
export const OUT_OF_DOMAIN_RUN_EXPIRED = '00000000-0000-4000-8000-000000000410';

const PROTEINS = [
  { uniprot_id: 'A6NMZ7', gene_symbol: 'COL6A6', protein_name: 'Collagen alpha-6(VI) chain', length: 2263 },
  { uniprot_id: 'P60484', gene_symbol: 'PTEN', protein_name: 'Phosphatidylinositol 3,4,5-trisphosphate 3-phosphatase and dual-specificity protein phosphatase PTEN', length: 403 },
  { uniprot_id: 'P04637', gene_symbol: 'TP53', protein_name: 'Cellular tumor antigen p53', length: 393 },
];

function nTiles(length: number): number {
  return Math.floor((length - 28) / 23) + 1;
}

function hash(s: string): number {
  let h = 2166136261;
  for (let i = 0; i < s.length; i += 1) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function unit(s: string): number {
  return hash(s) / 4294967295;
}

type Status = 'measured_in_domain' | 'measured_out_of_domain' | 'measured_unreliable' | 'predicted_in_domain' | 'predicted_out_of_domain' | 'unknown';

interface TileFixture {
  status: Status;
  psi: number | null;
  reads: number | null;
  scorable: boolean;
}

function tileFixture(acc: string, n: number): TileFixture {
  if (acc === 'A6NMZ7') {
    if (n === 28) return { status: 'measured_in_domain', psi: 1.88187026524536, reads: 38.380389871414, scorable: true };
    if (n === 5) return { status: 'measured_out_of_domain', psi: 4.8, reads: 51.2, scorable: true };
    if (n === 7) return { status: 'measured_unreliable', psi: 2.9, reads: 3.1, scorable: true };
    if (n === 9) return { status: 'unknown', psi: null, reads: null, scorable: true };
    if (n === 11) return { status: 'predicted_in_domain', psi: null, reads: null, scorable: true };
    if (n === 12) return { status: 'predicted_out_of_domain', psi: null, reads: null, scorable: true };
    if (n === 3 || n === 4) return { status: 'unknown', psi: null, reads: null, scorable: false };
  }
  const u = unit(`${acc}/${n}`);
  if (u < 0.15) return { status: 'unknown', psi: null, reads: null, scorable: true };
  if (u < 0.3) return { status: 'measured_out_of_domain', psi: 4.2 + u, reads: 40, scorable: true };
  return { status: 'measured_in_domain', psi: 1.2 + 2.6 * u, reads: 30 + 20 * u, scorable: true };
}

function tileSequence(acc: string, n: number): string {
  if (acc === 'A6NMZ7' && n === 28) return REAL_TILE;
  let s = '';
  for (let i = 0; i < 28; i += 1) s += AA.charAt(hash(`${acc}/${n}/${i}`) % 20);
  return s;
}

const SOURCE_ZHANG = {
  source_id: 'zhang2023-mendeley-v2',
  name: 'Zhang et al. 2023 saturation mutagenesis',
  version: 'Mendeley Data v2',
  license_name: 'CC BY 4.0',
  attribution_text: 'Zhang et al. 2023, Mol Cell (doi 10.17632/32h94v2yv2.2)',
};
const SOURCE_CLINVAR = {
  source_id: 'clinvar-2026-10',
  name: 'NCBI ClinVar',
  version: 'variant_summary 2026-10-12',
  license_name: 'NCBI terms of use (attribution required)',
  attribution_text: 'Variants from NCBI ClinVar (Landrum et al.), file of 2026-10-12.',
};
const CLINVAR_DISCLAIMER = 'ClinVar data are not for diagnostic use; they are shown for research only.';
const SOURCE_UNIPROT_FEATURES = {
  source_id: 'uniprot-features-2026_04',
  name: 'UniProtKB/Swiss-Prot human sequence features',
  version: 'release 2026_04, snapshot 2026-11-23',
  license_name: 'CC BY 4.0',
  attribution_text: 'UniProtKB/Swiss-Prot release 2026_04 sequence features, CC BY 4.0 (https://www.uniprot.org)',
};
const SOURCE_ALPHAFOLD = {
  source_id: 'alphafold-db',
  name: 'AlphaFold Protein Structure Database',
  version: 'prepared snapshot on this computer',
  license_name: 'CC BY 4.0',
  attribution_text: 'AlphaFold Protein Structure Database (Jumper et al. 2021; Varadi et al. 2024), CC BY 4.0',
};
const FEATURE_RELEASE = '2026_04';
const REFERENCE_RELEASE = '2026_03';

// A minimal but real mmCIF: three alanines with a B-factor (pLDDT) each, enough for the viewer to render and for a
// test to assert that the colouring follows the numbers rather than the file.
const MOCK_CIF = [
  'data_AF-A6NMZ7-F1',
  '#',
  'loop_',
  '_atom_site.group_PDB', '_atom_site.id', '_atom_site.type_symbol', '_atom_site.label_atom_id',
  '_atom_site.label_comp_id', '_atom_site.label_asym_id', '_atom_site.label_seq_id', '_atom_site.Cartn_x',
  '_atom_site.Cartn_y', '_atom_site.Cartn_z', '_atom_site.occupancy', '_atom_site.B_iso_or_equiv',
  '_atom_site.auth_seq_id', '_atom_site.auth_asym_id',
  'ATOM 1 N N ALA A 622 0.000 0.000 0.000 1.00 95.12 622 A',
  'ATOM 2 C CA ALA A 622 1.458 0.000 0.000 1.00 95.12 622 A',
  'ATOM 3 C C  ALA A 623 2.009 1.420 0.000 1.00 62.40 623 A',
  'ATOM 4 O O  ALA A 623 3.220 1.600 0.000 1.00 62.40 623 A',
  'ATOM 5 C CB ALA A 624 1.988 -0.773 -1.199 1.00 41.70 624 A',
  '#',
].join('\n');

function provenance(extra: { clinvar?: boolean; features?: boolean; structure?: boolean; modelId?: string } = {}) {
  const modelId = extra.modelId ?? MODEL_ID;
  return {
    model_id: modelId,
    model_kind: MODEL_KIND[modelId] ?? 'ridge_platt',
    weights_sha256: 'deadbeef'.repeat(8),
    feature_spec: 'm3-180: wt one-hot | mutant one-hot | tile composition | context -3..+3',
    event_definition: 'P(DeltaPSI >= 1.0)',
    evidence_label: 'development OOF benchmark, not external validation (MOCK FIXTURE: synthetic numbers, not model output)',
    domain_description: '28-mer internal tiles, GPS assay (Zhang 2023), intrinsic PSI(WT) <= 4.0',
    data_sources: extra.structure ? [SOURCE_ZHANG, SOURCE_ALPHAFOLD]
      : extra.features ? [SOURCE_ZHANG, SOURCE_UNIPROT_FEATURES]
      : extra.clinvar ? [SOURCE_ZHANG, SOURCE_CLINVAR] : [SOURCE_ZHANG],
    code_version: 'mock',
    generated_at: new Date().toISOString(),
    disclaimers: extra.clinvar
      ? ['Scores are for the assay and domain on which the model was evaluated. They are not probabilities of disease.', CLINVAR_DISCLAIMER]
      : ['Scores are for the assay and domain on which the model was evaluated. They are not probabilities of disease.'],
  };
}

function err(status: number, code: string, message: string, field: string | null = null, headers: Record<string, string> = {}): MockResponse {
  return { status, headers: { 'Content-Type': 'application/json', 'X-Request-Id': 'mock-req', ...headers }, body: JSON.stringify({ code, message, field }) };
}

function ok(body: unknown, headers: Record<string, string> = {}, status = 200): MockResponse {
  return { status, headers: { 'Content-Type': 'application/json', 'X-Request-Id': 'mock-req', ...headers }, body: JSON.stringify(body) };
}

interface Cell {
  position: number;
  wt_aa: string;
  mut_aa: string;
  score_dpsi_raw: number;
  p_dpsi_ge_1_calibrated: number;
  rank_in_tile: number;
  top10pct_in_tile: boolean;
  score_seed_sd: number | null;
  score_seed_min: number | null;
  score_seed_max: number | null;
}

const REAL_FIRST = [
  { mut: 'A', s: -0.04768813161, p: 0.02801670181 },
  { mut: 'C', s: -0.1650532933, p: 0.01836623325 },
  { mut: 'E', s: 0.1907540759, p: 0.06485567777 },
];

function makeCells(seq: string, real: boolean, seeds = false): Cell[] {
  const cells: Cell[] = [];
  for (let i = 0; i < 28; i += 1) {
    const wt = seq.charAt(i);
    for (const aa of AA) {
      if (aa === wt) continue;
      let s = (unit(`${seq}|${i}|${aa}`) - 0.45) * 2.4;
      // the second (ensemble) mock model scores differently, deterministically, so the two can be compared (2.2, 2.6)
      if (seeds) s = s * 0.75 + (unit(`${seq}|${i}|${aa}|m2`) - 0.5) * 1.2;
      let p = 1 / (1 + Math.exp(-(2.2 * s - 2.3)));
      const r = real && i === 0 ? REAL_FIRST.find((x) => x.mut === aa) : undefined;
      if (r) {
        s = r.s;
        p = r.p;
      }
      // Synthetic seed spread for the ensemble mock model (plan-system 1.3); null like the real npz model otherwise.
      const sd = seeds ? 0.02 + 0.3 * unit(`${seq}|${i}|${aa}|sd`) : null;
      cells.push({
        position: i + 1, wt_aa: wt, mut_aa: aa, score_dpsi_raw: s, p_dpsi_ge_1_calibrated: p, rank_in_tile: 0, top10pct_in_tile: false,
        score_seed_sd: sd, score_seed_min: sd === null ? null : s - 1.2 * sd, score_seed_max: sd === null ? null : s + 1.2 * sd,
      });
    }
  }
  const order = [...cells].sort((a, b) => b.score_dpsi_raw - a.score_dpsi_raw);
  order.forEach((c, i) => {
    c.rank_in_tile = i + 1;
    c.top10pct_in_tile = i + 1 <= 54;
  });
  return cells;
}

const WARN = {
  DOMAIN_UNKNOWN: 'The domain of this tile is unknown: it was not measured and no gate model covers it. The model was trained only on tiles with intrinsic wild-type PSI <= 4.0.',
  DOMAIN_UNRELIABLE: 'The measurement of this tile rests on too few reads; whether it is in the domain is uncertain.',
  PREDICTED_DOMAIN: 'The domain status of this tile was predicted by a gate model, not measured.',
  TRAINING_PEPTIDE: 'This tile is among the peptides the model was trained on; its scores are not an out-of-sample estimate.',
  OUT_OF_DOMAIN_OVERRIDDEN: 'This tile is outside the domain of the model and was scored by explicit override. The numbers are not meaningful.',
};

const ACC_RE = /^([OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2})$/;
const KNOWN_FIELDS = new Set(['sequence', 'uniprot_id', 'tile_index', 'model_id', 'calibrator', 'override_domain', 'ttl_days', 'format']);

type Parsed = { ok: true; result: unknown; request: Record<string, unknown> } | { ok: false; response: MockResponse };

function runPredict(body: string, extraFields: string[] = []): Parsed {
  if (body.length > 4096) return { ok: false, response: err(413, 'PAYLOAD_TOO_LARGE', 'The request is larger than 4 KiB.') };
  let req: Record<string, unknown>;
  try {
    const parsed: unknown = JSON.parse(body);
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) throw new Error('not an object');
    req = parsed as Record<string, unknown>;
  } catch {
    return { ok: false, response: err(400, 'INVALID_REQUEST', 'The request body is not valid JSON.') };
  }
  for (const k of Object.keys(req)) {
    if (!KNOWN_FIELDS.has(k) || (!['sequence', 'uniprot_id', 'tile_index', 'model_id', 'calibrator', 'override_domain'].includes(k) && !extraFields.includes(k))) {
      return { ok: false, response: err(422, 'INVALID_REQUEST', `Unknown field "${k}".`, k) };
    }
  }
  const hasSeq = 'sequence' in req;
  const hasAcc = 'uniprot_id' in req || 'tile_index' in req;
  if (hasSeq === hasAcc || (hasAcc && !('uniprot_id' in req && 'tile_index' in req))) {
    return { ok: false, response: err(422, 'INVALID_REQUEST', 'Give either a sequence, or a UniProt accession together with a tile index.') };
  }
  if ('model_id' in req && req.model_id !== MODEL_ID && req.model_id !== MOCK_SLOW_MODEL_ID) {
    return { ok: false, response: err(404, 'MODEL_NOT_FOUND', 'No frozen effect model has this id.', 'model_id') };
  }
  const override = req.override_domain === true;

  let seq: string;
  let tileInfo: Record<string, unknown>;
  let fx: TileFixture | null = null;
  let acc = '';
  let n = 0;
  if (hasSeq) {
    seq = String(req.sequence).trim().toUpperCase();
    if (seq.length !== 28) return { ok: false, response: err(422, 'INVALID_LENGTH', `The sequence must have exactly 28 amino acids; it has ${seq.length}.`, 'sequence') };
    const bad = [...seq].findIndex((c) => !AA.includes(c));
    if (bad >= 0) return { ok: false, response: err(422, 'INVALID_CHARACTER', `Position ${bad + 1}: '${seq.charAt(bad)}' is not a standard amino acid.`, 'sequence') };
    tileInfo = { uniprot_id: null, tile_index: null, start_pos: null, end_pos: null, sequence: seq };
  } else {
    acc = String(req.uniprot_id);
    if (!ACC_RE.test(acc)) return { ok: false, response: err(422, 'INVALID_REQUEST', 'This is not a UniProt accession.', 'uniprot_id') };
    const p = PROTEINS.find((x) => x.uniprot_id === acc);
    if (!p) return { ok: false, response: err(404, 'UNKNOWN_ACCESSION', `No reviewed human protein has the accession ${acc}.`, 'uniprot_id') };
    n = Number(req.tile_index);
    const max = nTiles(p.length);
    if (!Number.isInteger(n) || n < 1 || n > max) return { ok: false, response: err(422, 'TILE_OUT_OF_RANGE', `Tile ${String(req.tile_index)} does not exist; ${acc} has tiles 1 to ${max}.`, 'tile_index') };
    fx = tileFixture(acc, n);
    if (!fx.scorable) return { ok: false, response: err(422, 'TILE_NOT_SCORABLE', 'This tile cannot be scored because it contains a non-standard residue.', 'tile_index') };
    seq = tileSequence(acc, n);
    tileInfo = { uniprot_id: acc, tile_index: n, start_pos: (n - 1) * 23 + 1, end_pos: (n - 1) * 23 + 28, sequence: seq };
  }

  const status: Status = fx?.status ?? 'unknown';
  const warnings: { code: string; message: string }[] = [];
  if (status === 'measured_out_of_domain' || status === 'predicted_out_of_domain') {
    if (!override) {
      return {
        ok: false,
        response: err(422, 'OUT_OF_DOMAIN', `The wild-type PSI of this tile (${fx?.psi !== null && fx?.psi !== undefined ? fx.psi.toFixed(1) : 'predicted'}) is above the 4.0 limit of the training domain. Set override_domain to true to score it anyway.`),
      };
    }
    warnings.push({ code: 'OUT_OF_DOMAIN_OVERRIDDEN', message: WARN.OUT_OF_DOMAIN_OVERRIDDEN });
  }
  if (status === 'unknown') warnings.push({ code: 'DOMAIN_UNKNOWN', message: WARN.DOMAIN_UNKNOWN });
  if (status === 'measured_unreliable') warnings.push({ code: 'DOMAIN_UNRELIABLE', message: WARN.DOMAIN_UNRELIABLE });
  if (status.startsWith('predicted')) warnings.push({ code: 'PREDICTED_DOMAIN', message: WARN.PREDICTED_DOMAIN });
  const training = acc === 'A6NMZ7' && n === 28;
  if (training) warnings.push({ code: 'TRAINING_PEPTIDE', message: WARN.TRAINING_PEPTIDE });

  const message =
    status === 'measured_in_domain' ? 'Tile PSI measured in the GPS peptidome screen (replicate 1).'
    : status === 'unknown' ? 'No measurement or gate model covers this tile.'
    : status === 'measured_unreliable' ? 'Measured, but with too few reads to be reliable.'
    : status === 'measured_out_of_domain' ? 'Tile PSI measured in the GPS peptidome screen; above the training limit.'
    : 'Predicted by a gate model.';

  return {
    ok: true,
    request: req,
    result: {
      provenance: provenance({ modelId: typeof req.model_id === 'string' ? req.model_id : MODEL_ID }),
      tile: tileInfo,
      domain: { status, psi_wt_measured: fx?.psi ?? null, reads_measured: fx?.reads ?? null, gate_model_id: status.startsWith('predicted') ? 'mock-gate-r3-candidate' : null, message },
      warnings,
      cells: makeCells(seq, training, req.model_id === MOCK_SLOW_MODEL_ID),
    },
  };
}

function csvOf(result: { provenance: ReturnType<typeof provenance>; tile: { uniprot_id: string | null; tile_index: number | null }; domain: { status: string }; warnings: { code: string; message: string }[]; cells: Cell[] }): string {
  const p = result.provenance;
  const peptide = result.tile.uniprot_id ? `${result.tile.uniprot_id}_${result.tile.tile_index}` : 'user_seq';
  const lines = [
    `# model_id=${p.model_id}`,
    `# weights_sha256=${p.weights_sha256}`,
    `# event_definition=${p.event_definition}`,
    `# evidence_label=${p.evidence_label}`,
    `# domain_status=${result.domain.status}`,
    ...result.warnings.map((w) => `# warning=${w.code}`),
    `# data_sources=${p.data_sources.map((s) => s.source_id).join(',')}`,
    `# generated_at=${p.generated_at}`,
    '# disclaimer=Not a probability of disease; not for diagnostic use.',
    'peptide,tile,position,wt_aa,mut_aa,score_dpsi_raw,p_dpsi_ge_1_calibrated,rank_in_tile,top10pct_in_tile,score_seed_sd,score_seed_min,score_seed_max',
    ...result.cells.map((c) => {
      const seed = [c.score_seed_sd, c.score_seed_min, c.score_seed_max].map((v) => (v === null || v === undefined ? '' : v.toPrecision(10))).join(',');
      return `${peptide},${result.tile.tile_index ?? 0},${c.position},${c.wt_aa},${c.mut_aa},${c.score_dpsi_raw.toPrecision(10)},${c.p_dpsi_ge_1_calibrated.toPrecision(10)},${c.rank_in_tile},${c.top10pct_in_tile ? 1 : 0},${seed}`;
    }),
  ];
  return `${lines.join('\n')}\n`;
}

function fileResponse(result: ReturnType<typeof makePredictionForExport>, format: string): MockResponse {
  if (format === 'csv') return { status: 200, headers: { 'Content-Type': 'text/csv; charset=utf-8', 'X-Request-Id': 'mock-req' }, body: csvOf(result) };
  return ok({ ...result, exported_at: new Date().toISOString() });
}
type ExportShape = Parameters<typeof csvOf>[0];
function makePredictionForExport(r: unknown): ExportShape {
  return r as ExportShape;
}

interface StoredRun {
  result: unknown;
  token: string;
  expires: string;
}
const runs = new Map<string, StoredRun>();

export function resetMock(): void {
  runs.clear();
  resetWorkspace();
  resetAccounts();
}

function randomToken(): string {
  const bytes = new Uint8Array(24);
  crypto.getRandomValues(bytes);
  return Buffer.from(bytes).toString('base64url');
}

export function handle(method: string, rawUrl: string, headers: Record<string, string | undefined>, bodyText: string): MockResponse {
  const url = new URL(rawUrl, 'http://mock.local');
  const path = url.pathname;
  const m = method.toUpperCase();
  const get = (name: string) => headers[name.toLowerCase()] ?? headers[name];

  // block D: accounts, sharing and user administration; in the accounts mode also the guest restrictions
  const acc = handleAccounts(m, url, bodyText, { ok, err });
  if (acc) return acc;

  if ((path === '/v1/admin/status' && m === 'GET') || (path === '/v1/admin/registry/reload' && m === 'POST')) {
    // plan-system 4.2, synthetic
    return ok({
      generated_at: new Date().toISOString(), version: 'mock', code_version: '0.1.0', schema_revision: '0007',
      models: { default_model_id: MODEL_ID, default_source: 'registry', gate_model_id: 'mock-gate-r3-candidate',
        loaded: [{ model_id: MODEL_ID, kind: 'ridge_platt', weights_sha256: 'deadbeef'.repeat(8), expected_tile_seconds: 0.02 }, { model_id: MOCK_SLOW_MODEL_ID, kind: 'torch_lora', weights_sha256: 'feedface'.repeat(8), expected_tile_seconds: 38 }],
        not_loaded: [{ model_id: 'mock-retired-v0', reason: 'model status is retired; only frozen models serve' }] },
      cache: { mode: 'memory', entries: 3, max_entries: 512, hits: 5, misses: 3, disk_hits: 0, disk_writes: 0, errors: 0 },
      etl: { status: 'succeeded', started_at: '2026-11-17T10:00:00+00:00', finished_at: '2026-11-17T10:02:00+00:00', git_commit: 'mock', numbers: { proteins: 20420, tiles: 482216 } },
      queue: { jobs_by_state: { completed: 2 }, items_pending: 0, items_running: 0, oldest_open_job_seconds: null },
      workers: { alive: 1, alive_after_seconds: 30, recent: [{ owner: 'mock-host:1:abcd', alive: true, started_at: '2026-11-18T08:00:00+00:00', last_seen_at: '2026-11-18T09:00:00+00:00', stopped_at: null, items_done: 42 }] },
      storage: { database_bytes: 522055680, workspace: { bytes: 300434, files: 2 } },
    });
  }
  if (path === '/healthz' && m === 'GET') return ok({ status: 'ok', version: 'mock', model_loaded: true, default_model_id: MODEL_ID, database: 'ok' });

  if (path === '/v1/predict' && m === 'POST') {
    const r = runPredict(bodyText);
    return r.ok ? ok(r.result, { 'Cache-Control': 'no-store' }) : r.response;
  }

  if (path === '/v1/export' && m === 'POST') {
    const r = runPredict(bodyText, ['format']);
    if (!r.ok) return r.response;
    const fmt = String(r.request.format ?? '');
    if (fmt !== 'csv' && fmt !== 'json') return err(400, 'INVALID_FORMAT', 'The format must be csv or json.', 'format');
    return fileResponse(makePredictionForExport(r.result), fmt);
  }

  if (path === '/v1/proteins' && m === 'GET') {
    const q = (url.searchParams.get('query') ?? '').trim();
    if (q.length < 2 || q.length > 32) return err(422, 'INVALID_REQUEST', 'The query must have 2 to 32 characters.', 'query');
    const needle = q.toUpperCase();
    const items = PROTEINS.filter((p) => (p.gene_symbol ?? '').startsWith(needle) || p.uniprot_id.startsWith(needle)).map((p) => ({ ...p, n_tiles: nTiles(p.length) }));
    return ok({ items });
  }

  const tiles = /^\/v1\/proteins\/([^/]+)\/tiles$/.exec(path);
  if (tiles && m === 'GET') {
    const acc = decodeURIComponent(tiles[1] ?? '');
    const p = PROTEINS.find((x) => x.uniprot_id === acc);
    if (!p) return err(404, 'UNKNOWN_ACCESSION', `No reviewed human protein has the accession ${acc}.`);
    const list = Array.from({ length: nTiles(p.length) }, (_, i) => {
      const n = i + 1;
      const f = tileFixture(acc, n);
      return { tile_index: n, start_pos: i * 23 + 1, end_pos: i * 23 + 28, sequence: tileSequence(acc, n), scorable: f.scorable, domain_status: f.status, psi_wt_measured: f.psi, reads_measured: f.reads };
    });
    return ok({ protein: { ...p, n_tiles: list.length }, tiles: list, provenance: provenance() });
  }

  const overlay = /^\/v1\/proteins\/([^/]+)\/tiles\/(\d+)\/(measured|clinvar|features)$/.exec(path);
  if (overlay && m === 'GET') {
    const acc = decodeURIComponent(overlay[1] ?? '');
    const n = Number(overlay[2]);
    const p = PROTEINS.find((x) => x.uniprot_id === acc);
    if (!p) return err(404, 'UNKNOWN_ACCESSION', `No reviewed human protein has the accession ${acc}.`);
    if (n < 1 || n > nTiles(p.length)) return err(404, 'TILE_OUT_OF_RANGE', `Tile ${n} does not exist.`);
    const tile = { uniprot_id: acc, tile_index: n, start_pos: (n - 1) * 23 + 1, end_pos: (n - 1) * 23 + 28, sequence: tileSequence(acc, n) };
    const training = acc === 'A6NMZ7' && n === 28;
    if (overlay[3] === 'measured') {
      const cells = training
        ? [3, 7, 10, 14, 17, 20, 25].flatMap((pos) => ['A', 'W', 'R'].filter((a) => a !== REAL_TILE.charAt(pos - 1)).map((a) => ({ position: pos, mut_aa: a, delta_psi: Number(((unit(`m${pos}${a}`) - 0.3) * 2.2).toFixed(2)), in_training_set: true })))
        : [];
      return ok({ tile, cells, provenance: provenance() });
    }
    if (overlay[3] === 'features') {
      // plan-system 2.4. One protein of the fixture (P04637) is deliberately not comparable between the two
      // releases, so the interface can be seen saying "not comparable" rather than "no features".
      if (acc === 'P04637') {
        return ok({
          tile, state: 'sequence_not_comparable', features: [], feature_release: FEATURE_RELEASE,
          reference_release: REFERENCE_RELEASE,
          reason: 'The sequence of this protein differs between the reference release served here and the release '
            + 'the features were curated on, so no feature coordinate can be carried over. Nothing was realigned.',
          provenance: provenance({ features: true }),
        });
      }
      // plan-system 10.5: tile 27 carries only features that cover the whole tile, so the interface can be seen
      // summarising them instead of drawing five identical full-height bands (the real `P04637` tile 10 case).
      if (acc === 'A6NMZ7' && n === 27) {
        return ok({
          tile,
          state: 'available',
          features: [
            { kind: 'Region', start_pos: 20, end_pos: 1391, tile_start: 1, tile_end: 28, note: 'Nonhelical region', evidence: 'ECO:0000256' },
            { kind: 'Domain', start_pos: 599, end_pos: 768, tile_start: 1, tile_end: 28, note: 'VWFA 4', evidence: null },
          ],
          feature_release: FEATURE_RELEASE,
          reference_release: REFERENCE_RELEASE,
          reason: null,
          provenance: provenance({ features: true }),
        });
      }
      const features = training
        ? [
            { kind: 'Region', start_pos: 20, end_pos: 1391, tile_start: 1, tile_end: 28, note: 'Nonhelical region', evidence: 'ECO:0000256' },
            { kind: 'Modified residue', start_pos: 631, end_pos: 631, tile_start: 10, tile_end: 10, note: 'Phosphoserine; by CK2', evidence: 'ECO:0000250' },
            { kind: 'Cross-link', start_pos: 635, end_pos: 635, tile_start: 14, tile_end: 14, note: 'Glycyl lysine isopeptide (Lys-Gly) (interchain with G-Cter in ubiquitin)', evidence: 'ECO:0000269|PubMed:21873635' },
            { kind: 'Region', start_pos: 620, end_pos: 644, tile_start: 1, tile_end: 23, note: 'Disordered', evidence: 'ECO:0000256' },
            { kind: 'Motif', start_pos: 637, end_pos: 641, tile_start: 16, tile_end: 20, note: 'Degron motif', evidence: 'ECO:0000255' },
          ]
        : [];
      return ok({
        tile,
        state: features.length > 0 ? 'available' : 'no_match',
        features,
        feature_release: FEATURE_RELEASE,
        reference_release: REFERENCE_RELEASE,
        reason: features.length > 0 ? null
          : 'This protein is comparable between the two releases and the loaded release holds no feature of these '
            + 'kinds in this tile. That is not evidence that the residues carry no modification.',
        provenance: provenance({ features: true }),
      });
    }
    const variants = training
      ? [
          { variation_id: 900001, protein_pos: 635, position: 14, ref_aa: 'P', alt_aa: 'L', clinsig: 'likely_benign', review_status: 'criteria provided, single submitter', last_evaluated: '2024-03-01' },
          { variation_id: 900002, protein_pos: 631, position: 10, ref_aa: 'G', alt_aa: 'R', clinsig: 'pathogenic', review_status: 'criteria provided, multiple submitters', last_evaluated: '2025-01-15' },
          { variation_id: 900003, protein_pos: 628, position: 7, ref_aa: 'D', alt_aa: 'N', clinsig: 'vus', review_status: 'criteria provided, single submitter', last_evaluated: '2023-11-20' },
          { variation_id: 900004, protein_pos: 641, position: 20, ref_aa: 'M', alt_aa: 'V', clinsig: 'benign', review_status: 'reviewed by expert panel', last_evaluated: '2022-06-09' },
          { variation_id: 900005, protein_pos: 638, position: 17, ref_aa: 'F', alt_aa: 'L', clinsig: 'conflicting', review_status: 'conflicting classifications', last_evaluated: '2024-09-30' },
          { variation_id: 900006, protein_pos: 625, position: 4, ref_aa: 'F', alt_aa: 'S', clinsig: 'likely_pathogenic', review_status: 'criteria provided, single submitter', last_evaluated: '2025-05-05' },
        ]
      : [];
    return ok({ tile, variants, clinvar_file_date: '2026-10-12', provenance: provenance({ clinvar: true }) });
  }

  // plan-system 2.5: the predicted structure. A6NMZ7 has one; P04637 is deliberately not comparable, so the
  // interface can be seen saying so; everything else is simply not prepared on this computer.
  const structure = /^\/v1\/proteins\/([^/]+)\/structure(\/file)?$/.exec(path);
  if (structure && m === 'GET') {
    const acc = decodeURIComponent(structure[1] ?? '');
    const p = PROTEINS.find((x) => x.uniprot_id === acc);
    if (!p) return err(404, 'UNKNOWN_ACCESSION', `No reviewed human protein has the accession ${acc}.`);
    const available = acc === 'A6NMZ7';
    if (structure[2]) {
      if (!available) {
        return err(404, 'STRUCTURE_NOT_AVAILABLE', 'No usable predicted model is available for this protein.');
      }
      return { status: 200, headers: { 'Content-Type': 'chemical/x-cif' }, body: MOCK_CIF };
    }
    const states: Record<string, [string, string | null]> = {
      A6NMZ7: ['available', null],
      P04637: ['sequence_not_comparable', 'The AlphaFold model was built on a different sequence from the one '
        + 'served here, so its residue numbers do not correspond to the tiles. No model is shown and nothing was '
        + 'offset to fit.'],
    };
    const [state, reason] = states[acc] ?? ['not_prepared', 'This protein is not among the structures prepared on '
      + 'this computer, and this instance does not reach AlphaFold.'];
    return ok({
      uniprot_id: acc,
      state,
      reason,
      entry_id: available ? `AF-${acc}-F1` : null,
      alphafold_version: available ? 6 : null,
      model_created: available ? '2025-08-01T00:00:00Z' : null,
      residues: available ? p.length : null,
      global_plddt: available ? 74.8 : null,
      plddt_fractions: available ? { very_low: 0.3, low: 0.1, confident: 0.07, very_high: 0.53 } : null,
      reference_release: '2026_03',
      provenance: provenance({ structure: true }),
    });
  }

  if (path === '/v1/models' && m === 'GET') {
    return ok({
      items: [
        { model_id: MODEL_ID, role: 'effect', kind: 'ridge_platt', status: 'frozen', is_default: true, serving: true, not_serving_reason: null, expected_tile_seconds: 0.02 },
        { model_id: MOCK_SLOW_MODEL_ID, role: 'effect', kind: 'torch_lora', status: 'frozen', is_default: false, serving: true, not_serving_reason: null, expected_tile_seconds: 38 },
        { model_id: MOCK_RETIRED_MODEL_ID, role: 'effect', kind: 'ridge_platt', status: 'retired', is_default: false, serving: false, not_serving_reason: 'model status is retired; only frozen models serve', expected_tile_seconds: null },
        { model_id: 'mock-gate-r3-candidate', role: 'gate', kind: 'ridge', status: 'candidate', is_default: false, serving: false, not_serving_reason: 'not the domain gate loaded by this service', expected_tile_seconds: null },
      ],
    });
  }
  const model = /^\/v1\/models\/([^/]+)$/.exec(path);
  if (model && m === 'GET') {
    const id = decodeURIComponent(model[1] ?? '');
    if (id !== MODEL_ID && id !== MOCK_SLOW_MODEL_ID) return err(404, 'MODEL_NOT_FOUND', 'No model has this id.');
    return ok({
      model_id: id,
      role: 'effect',
      kind: MODEL_KIND[id],
      status: 'frozen',
      is_default: id === MODEL_ID,
      serving: true,
      not_serving_reason: null,
      expected_tile_seconds: id === MODEL_ID ? 0.02 : 38,
      weights_sha256: 'deadbeef'.repeat(8),
      event_definition: 'P(DeltaPSI >= 1.0)',
      domain_description: '28-mer internal tiles, GPS assay (Zhang 2023), intrinsic PSI(WT) <= 4.0',
      evidence_label: 'development OOF benchmark, not external validation (MOCK FIXTURE: synthetic numbers, not model output)',
      metrics: { oof_auroc: { estimate: 0.8208 }, brier: { platt: 0.0925, raw: 0.1272 }, top10_enrichment: { estimate: 4.02, ci95: [3.7, 4.35] }, source_file: 'research/calibration-p6-2026-10-22/results.json', curve_source_file: 'research/learning-curve-2026-10-22/results.json' },
      metrics_source_file: 'calibration-p6-2026-10-22/results.json (values copied for interface development)',
      calibration: { method: 'platt', event: 'P(DeltaPSI >= 1.0)' },
      dome: {
        data: [
          { label: 'Sources', value: 'Zhang et al. 2023 (MOCK FIXTURE)' },
          { label: 'Domain of the training data', value: '28-mer internal tiles, GPS assay (Zhang 2023), intrinsic PSI(WT) <= 4.0' },
          { label: 'Evaluation population', value: 'not recorded' },
          { label: 'Evaluation size', value: 'not recorded' },
        ],
        optimization: [
          { label: 'Model kind', value: MODEL_KIND[id] ?? 'not recorded' },
          { label: 'Calibration method', value: 'platt' },
          { label: 'Calibration fitted on', value: 'not recorded' },
        ],
        model: [
          { label: 'Output', value: 'P(DeltaPSI >= 1.0)' },
          { label: 'Weights SHA-256', value: 'deadbeef'.repeat(8) },
        ],
        evaluation: [
          { label: 'Evidence', value: 'development OOF benchmark, not external validation (MOCK FIXTURE)' },
          { label: 'Recorded limitations', value: 'not recorded' },
        ],
      },
      trained_on_sources: [SOURCE_ZHANG],
      card_markdown: [
        '# Mock model card',
        'This card is a fixture for developing the interface. The numbers are not produced by the running service.',
        '## Known limitations',
        '- Probabilities are about 13 % low on the original domain.',
        '- Development benchmark; no external validation exists.',
      ].join('\n'),
      not_used_sources: [
        { source_id: 'koren2018-nihms967427', name: 'Koren et al. 2018, Cell, Table S4', reason: 'No open licence, internal use only; it failed the data gate (5 new clusters against 20 required).' },
        { source_id: 'metadegron', name: 'MetaDegron tables and ELM-derived degron motifs', reason: 'Repository without a licence; labels are binary, not DeltaPSI.' },
        { source_id: 'elm-academic', name: 'ELM database (degron motif instances)', reason: 'Academic licence; internal provenance checks only.' },
        { source_id: 'larsen2025-github', name: 'Larsen et al. 2025, transcription-factor tiles', reason: 'Licence of the data files unconfirmed.' },
      ],
      frozen_at: '2026-10-22T00:00:00Z',
    });
  }

  if (path === '/v1/sources' && m === 'GET') {
    return ok({
      items: [
        { ...SOURCE_ZHANG, citation: 'Zhang et al. 2023', url: 'https://doi.org/10.17632/32h94v2yv2.2', disclaimer_text: null },
        { source_id: 'uniprot-2026-03', name: 'UniProtKB/Swiss-Prot', version: 'release 2026_03', citation: 'UniProt Consortium', url: 'https://www.uniprot.org', license_name: 'CC BY 4.0', attribution_text: 'UniProt Consortium, UniProtKB/Swiss-Prot 2026_03.', disclaimer_text: null },
        { ...SOURCE_CLINVAR, citation: 'Landrum et al.', url: 'https://www.ncbi.nlm.nih.gov/clinvar/', disclaimer_text: CLINVAR_DISCLAIMER },
        { ...SOURCE_UNIPROT_FEATURES, citation: 'The UniProt Consortium, UniProt Knowledgebase, release 2026_04', url: 'https://www.uniprot.org', disclaimer_text: null },
        { ...SOURCE_ALPHAFOLD, citation: 'Jumper et al. 2021; Varadi et al. 2024', url: 'https://alphafold.ebi.ac.uk/', disclaimer_text: 'AlphaFold models are predictions, not experimental structures. A region with pLDDT below 70 is not reliable.' },
      ],
    });
  }

  // plan-system 3.2: one file in use and one loaded beside it, so the interface can show a real difference.
  if (path === '/v1/sources/clinvar' && m === 'GET') {
    return ok({
      active: { snapshot_id: '11111111-1111-4111-8111-111111111111', clinvar_file_date: '2026-10-12',
                scope: 'in-tiles', state: 'active', loaded_at: '2026-10-13T08:00:00Z', variant_count: 1842 },
      available: [{
        snapshot_id: '22222222-2222-4222-8222-222222222222', clinvar_file_date: '2026-11-09',
        scope: 'in-tiles', state: 'available', loaded_at: '2026-11-10T09:30:00Z', variant_count: 1871,
        difference_from_active: {
          counts: { old_total: 1842, new_total: 1871, added: 34, removed: 5, reclassified: 2, unchanged: 1835 },
          added: [], removed: [],
          reclassified: [
            { variation_id: 404101, uniprot_acc: 'A6NMZ7', protein_pos: 646, ref_aa: 'G', alt_aa: 'R',
              clinsig: 'likely_pathogenic', clinsig_before: 'vus' },
            { variation_id: 404137, uniprot_acc: 'A6NMZ7', protein_pos: 651, ref_aa: 'P', alt_aa: 'L',
              clinsig: 'vus', clinsig_before: 'likely_benign' },
          ],
          truncated: { added: 0, removed: 0, reclassified: 0 },
        },
      }],
      note: 'A loaded snapshot does not change what this instance serves until it is activated with the ETL, and '
        + 'activating one never changes a saved analysis: each keeps the ClinVar overlay stored with it.',
    });
  }

  if (path === '/v1/runs' && m === 'POST') {
    const r = runPredict(bodyText, ['ttl_days']);
    if (!r.ok) return r.response;
    const days = Number(r.request.ttl_days ?? 7);
    const id = crypto.randomUUID();
    const token = randomToken();
    const expires = new Date(Date.now() + days * 86_400_000).toISOString();
    runs.set(id, { result: r.result, token, expires });
    return ok({ run_id: id, share_token: token, expires_at: expires, result: r.result }, {}, 201);
  }

  const run = /^\/v1\/runs\/([^/]+)(\/export)?$/.exec(path);
  if (run && m === 'GET') {
    const id = decodeURIComponent(run[1] ?? '');
    const token = get('x-share-token');
    if (!token) return err(401, 'TOKEN_REQUIRED', 'A share token is required.');
    if (id === OUT_OF_DOMAIN_RUN_EXPIRED) return err(410, 'RUN_EXPIRED', 'This shared result has expired.');
    const stored = runs.get(id);
    if (!stored || stored.token !== token) return err(404, 'RUN_NOT_FOUND', 'No shared result matches this link.');
    if (run[2]) {
      const fmt = url.searchParams.get('format');
      if (fmt !== 'csv' && fmt !== 'json') return err(400, 'INVALID_FORMAT', 'The format must be csv or json.', 'format');
      return fileResponse(makePredictionForExport(stored.result), fmt);
    }
    return ok(stored.result);
  }

  const ws = handleWorkspace(m, url, headers, bodyText, {
    predict: (b) => runPredict(b),
    ok,
    err,
    exportResult: (result, format) =>
      format === 'csv' || format === 'json' ? fileResponse(makePredictionForExport(result), format) : err(400, 'INVALID_FORMAT', 'The format must be csv or json.', 'format'),
    proteins: PROTEINS,
    tileSequence,
  });
  if (ws) return ws;

  return err(404, 'INVALID_REQUEST', 'No such endpoint.');
}
