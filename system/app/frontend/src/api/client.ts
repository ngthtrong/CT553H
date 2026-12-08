import { ApiError, type ClientErrorCode } from './errors';
import type {
  AdminMail,
  AdminSessionPage,
  AdminStatus,
  AdminUsage,
  AdminUser,
  AdminUserPage,
  AuditPage,
  AuthAccepted,
  AuthMe,
  DemoTiles,
  InstanceSettings,
  Invitation,
  Member,
  MemberList,
  QuotaLimits,
  QuotaUsage,
  ResetCode,
  AgreementSeries,
  ClinvarOverlay,
  ClinvarSnapshots,
  Comparison,
  ComparisonPage,
  ComparisonRequest,
  DataSource,
  Dataset,
  DatasetPage,
  ExportFormat,
  FeatureOverlay,
  Health,
  ImportMetadata,
  Job,
  JobFootprint,
  JobItemPage,
  JobPage,
  JobRequest,
  MavedbMappingReport,
  MeasuredOverlay,
  ModelCard,
  ModelComparison,
  ModelComparisonPage,
  ModelSummary,
  PackageImportReport,
  PredictionResult,
  Project,
  ProjectPage,
  ProteinSummary,
  RunCreated,
  StructureInfo,
  SavedAnalysis,
  SavedAnalysisPage,
  Suggestions,
  TileList,
  TileRequest,
} from './types';

// Empty in production and in the dev proxy (same origin). Tests point it at the MSW server.
const BASE: string = import.meta.env.VITE_API_BASE ?? '';

async function toApiError(res: Response): Promise<ApiError> {
  const requestId = res.headers.get('X-Request-Id');
  const ra = res.headers.get('Retry-After');
  const retryAfter = ra !== null && /^\d+$/.test(ra) ? Number(ra) : null;
  let code: ClientErrorCode = res.status === 503 ? 'SERVICE_UNAVAILABLE' : 'BAD_RESPONSE';
  let message = `The service answered with HTTP ${res.status}.`;
  let field: string | null = null;
  let dependencies: Record<string, number> | null = null;
  try {
    const body: unknown = await res.json();
    if (body && typeof body === 'object' && 'code' in body && 'message' in body) {
      const b = body as { code: ClientErrorCode; message: string; field?: string | null; dependencies?: Record<string, number> };
      code = b.code;
      message = b.message;
      field = b.field ?? null;
      dependencies = b.dependencies ?? null;
    }
  } catch {
    // A proxy error page (for example nginx 502) is not JSON; the generic message above stands.
  }
  return new ApiError({ status: res.status, code, message, field, retryAfter, requestId, dependencies });
}

async function send(path: string, init: RequestInit = {}): Promise<Response> {
  let res: Response;
  try {
    res = await fetch(BASE + path, init);
  } catch (e) {
    if (e instanceof DOMException && e.name === 'AbortError') {
      throw new ApiError({ status: 0, code: 'ABORTED', message: 'The request was cancelled.' });
    }
    throw new ApiError({ status: 0, code: 'NETWORK', message: 'The service could not be reached.' });
  }
  if (!res.ok) throw await toApiError(res);
  return res;
}

async function json<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await send(path, init);
  try {
    return (await res.json()) as T;
  } catch {
    throw new ApiError({ status: res.status, code: 'BAD_RESPONSE', message: 'The service sent an unreadable answer.' });
  }
}

/** A body that is not JSON (plan-system 2.5: the mmCIF model). The same error handling as `json`. */
async function text(path: string, init?: RequestInit): Promise<string> {
  const res = await send(path, init);
  try {
    return await res.text();
  } catch {
    throw new ApiError({ status: res.status, code: 'BAD_RESPONSE', message: 'The service sent an unreadable answer.' });
  }
}

function post(body: unknown, signal?: AbortSignal): RequestInit {
  return { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal };
}

function jsonBody(method: string, body: unknown): RequestInit {
  return { method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) };
}

const id = (v: string) => encodeURIComponent(v);
const pageQuery = (offset = 0, limit = 50) => `offset=${offset}&limit=${limit}`;
/** `&key=value` for each filter that is set; an empty or undefined one is left out. */
const filterQuery = (f: Record<string, string | number | undefined>) =>
  Object.entries(f).filter(([, v]) => v !== undefined && v !== '').map(([k, v]) => `&${k}=${encodeURIComponent(String(v))}`).join('');

/** Workspace operations (projects, analyses, jobs, datasets, comparisons). Ids only in URLs, never sequences. */
export const workspace = {
  /** plan-system 10.4: `q` filters by name and `sort` orders, both in the database. */
  listProjects: (offset = 0, limit = 50, signal?: AbortSignal, opts: { q?: string; sort?: string } = {}) =>
    json<ProjectPage>(`/v1/projects?${pageQuery(offset, limit)}`
      + (opts.q ? `&q=${encodeURIComponent(opts.q)}` : '')
      + (opts.sort && opts.sort !== 'updated' ? `&sort=${encodeURIComponent(opts.sort)}` : ''), { signal }),
  createProject: (name: string, description = '') => json<Project>('/v1/projects', post({ name, description })),
  getProject: (pid: string, signal?: AbortSignal) => json<Project>(`/v1/projects/${id(pid)}`, { signal }),
  renameProject: (pid: string, body: { name?: string; description?: string }) => json<Project>(`/v1/projects/${id(pid)}`, jsonBody('PATCH', body)),
  /** Without confirm the server answers 409 with the dependency counts and deletes nothing. */
  deleteProject: async (pid: string, confirm: boolean) => {
    await send(`/v1/projects/${id(pid)}?confirm=${confirm}`, { method: 'DELETE' });
  },

  listAnalyses: (pid: string, offset = 0, limit = 50, signal?: AbortSignal) =>
    json<SavedAnalysisPage>(`/v1/projects/${id(pid)}/analyses?${pageQuery(offset, limit)}`, { signal }),
  saveAnalysis: (pid: string, request: TileRequest, parentAnalysisId?: string) =>
    json<SavedAnalysis>(`/v1/projects/${id(pid)}/analyses`, post(parentAnalysisId ? { request, parent_analysis_id: parentAnalysisId } : { request })),
  getAnalysis: (aid: string, signal?: AbortSignal) => json<SavedAnalysis>(`/v1/analyses/${id(aid)}`, { signal }),
  deleteAnalysis: async (aid: string, confirm: boolean) => {
    await send(`/v1/analyses/${id(aid)}?confirm=${confirm}`, { method: 'DELETE' });
  },
  /** plan-system 3.5: address of the self-contained HTML report (an id only); opened in a new tab, printed to PDF. */
  reportUrl: (aid: string) => `${BASE}/v1/analyses/${id(aid)}/report?format=html`,
  exportAnalysis: async (aid: string, format: ExportFormat, comparisonId?: string): Promise<Blob> =>
    (await send(`/v1/analyses/${id(aid)}/export?format=${format}${comparisonId ? `&comparison_id=${id(comparisonId)}` : ''}`)).blob(),

  /** plan-system 3.6: the whole project as a package, and an import that always creates a new project. */
  exportProjectPackage: async (pid: string): Promise<Blob> =>
    (await send(`/v1/projects/${id(pid)}/package`)).blob(),
  importProjectPackage: (file: File) => {
    const form = new FormData();
    form.append('file', file);
    return json<PackageImportReport>('/v1/projects/package', { method: 'POST', body: form });
  },

  listJobs: (pid: string, offset = 0, limit = 50, signal?: AbortSignal) => json<JobPage>(`/v1/projects/${id(pid)}/jobs?${pageQuery(offset, limit)}`, { signal }),
  submitJob: (pid: string, body: JobRequest) => json<Job>(`/v1/projects/${id(pid)}/jobs`, post(body)),
  getJob: (jid: string, signal?: AbortSignal) => json<Job>(`/v1/jobs/${id(jid)}`, { signal }),
  listJobItems: (jid: string, offset = 0, limit = 50, signal?: AbortSignal) => json<JobItemPage>(`/v1/jobs/${id(jid)}/items?${pageQuery(offset, limit)}`, { signal }),
  getJobFootprint: (jid: string, signal?: AbortSignal, inputId?: string) =>
    json<JobFootprint>(`/v1/jobs/${id(jid)}/footprint${inputId ? `?input_id=${encodeURIComponent(inputId)}` : ''}`, { signal }),
  cancelJob: (jid: string) => json<Job>(`/v1/jobs/${id(jid)}/cancel`, { method: 'POST' }),
  exportJob: async (jid: string, format: ExportFormat): Promise<Blob> => (await send(`/v1/jobs/${id(jid)}/export?format=${format}`)).blob(),

  listDatasets: (pid: string, offset = 0, limit = 50, signal?: AbortSignal) =>
    json<DatasetPage>(`/v1/projects/${id(pid)}/datasets?${pageQuery(offset, limit)}`, { signal }),
  previewImport: (pid: string, file: File, metadata: ImportMetadata) => {
    const form = new FormData();
    form.append('metadata', JSON.stringify(metadata));
    form.append('file', file);
    return json<Dataset>(`/v1/projects/${id(pid)}/datasets`, { method: 'POST', body: form });
  },
  /** plan-system 3.1: stage a MaveDB score set by URN through the ordinary import pipeline. */
  importMavedb: (pid: string, urn: string) =>
    json<{ dataset: Dataset; mavedb: MavedbMappingReport }>(`/v1/projects/${id(pid)}/datasets/mavedb`, post({ urn })),
  getDataset: (did: string, signal?: AbortSignal) => json<Dataset>(`/v1/datasets/${id(did)}`, { signal }),
  commitDataset: (did: string, acknowledgeWarnings: boolean) =>
    json<Dataset>(`/v1/datasets/${id(did)}`, post({ action: 'commit', acknowledge_warnings: acknowledgeWarnings })),
  deleteDataset: async (did: string, confirm: boolean) => {
    await send(`/v1/datasets/${id(did)}?confirm=${confirm}`, { method: 'DELETE' });
  },

  /** plan-system 2.2: two saved analyses of one tile, usually two models; save=true stores it in the project. */
  compareAnalyses: (analysisA: string, analysisB: string, save = false) =>
    json<ModelComparison>('/v1/analyses/compare', post({ analysis_a: analysisA, analysis_b: analysisB, save })),
  getModelComparison: (cid: string, signal?: AbortSignal) => json<ModelComparison>(`/v1/model-comparisons/${id(cid)}`, { signal }),
  listModelComparisons: (pid: string, analysisId?: string, signal?: AbortSignal) =>
    json<ModelComparisonPage>(`/v1/projects/${id(pid)}/model-comparisons?limit=200${analysisId ? `&analysis_id=${id(analysisId)}` : ''}`, { signal }),
  exportModelComparison: async (cid: string, format: ExportFormat): Promise<Blob> =>
    (await send(`/v1/model-comparisons/${id(cid)}/export?format=${format}`)).blob(),
  /** plan-system 2.6: candidates to verify, optionally against another analysis of the same tile. */
  getSuggestions: (aid: string, compareWith?: string, signal?: AbortSignal) =>
    json<Suggestions>(`/v1/analyses/${id(aid)}/suggestions?limit=30${compareWith ? `&compare_with=${id(compareWith)}` : ''}`, { signal }),
  exportSuggestions: async (aid: string, compareWith?: string): Promise<Blob> =>
    (await send(`/v1/analyses/${id(aid)}/suggestions?limit=30&format=csv${compareWith ? `&compare_with=${id(compareWith)}` : ''}`)).blob(),
  /** plan-system 4.4: agreement with imported measurements over time (warnings only). */
  getAgreement: (pid: string, signal?: AbortSignal) => json<AgreementSeries>(`/v1/projects/${id(pid)}/agreement`, { signal }),
  listComparisons: (aid: string, signal?: AbortSignal) => json<ComparisonPage>(`/v1/analyses/${id(aid)}/comparisons?limit=200`, { signal }),
  compare: (aid: string, body: ComparisonRequest) => json<Comparison>(`/v1/analyses/${id(aid)}/comparisons`, post(body)),
  getComparison: (cid: string, signal?: AbortSignal) => json<Comparison>(`/v1/comparisons/${id(cid)}`, { signal }),
};

export const api = {
  predict: (req: TileRequest, signal?: AbortSignal) => json<PredictionResult>('/v1/predict', post(req, signal)),

  searchProteins: (query: string, signal?: AbortSignal) =>
    json<{ items: ProteinSummary[] }>(`/v1/proteins?query=${encodeURIComponent(query)}&limit=10`, { signal }),

  listTiles: (acc: string, signal?: AbortSignal) =>
    json<TileList>(`/v1/proteins/${encodeURIComponent(acc)}/tiles`, { signal }),

  getMeasured: (acc: string, n: number, signal?: AbortSignal) =>
    json<MeasuredOverlay>(`/v1/proteins/${encodeURIComponent(acc)}/tiles/${n}/measured`, { signal }),

  getClinvar: (acc: string, n: number, signal?: AbortSignal) =>
    json<ClinvarOverlay>(`/v1/proteins/${encodeURIComponent(acc)}/tiles/${n}/clinvar`, { signal }),

  /** plan-system 2.4: the curated UniProt features that overlap the tile. */
  getTileFeatures: (acc: string, n: number, signal?: AbortSignal) =>
    json<FeatureOverlay>(`/v1/proteins/${encodeURIComponent(acc)}/tiles/${n}/features`, { signal }),

  /** plan-system 2.5: whether a predicted model may be shown for this protein. Metadata only. */
  getStructure: (acc: string, signal?: AbortSignal) =>
    json<StructureInfo>(`/v1/proteins/${encodeURIComponent(acc)}/structure`, { signal }),

  /** The mmCIF itself, as text. Requested only when the viewer is opened. */
  getStructureFile: (acc: string, signal?: AbortSignal) =>
    text(`/v1/proteins/${encodeURIComponent(acc)}/structure/file`, { signal }),

  listModels: (signal?: AbortSignal) => json<{ items: ModelSummary[] }>('/v1/models', { signal }),

  getModel: (id: string, signal?: AbortSignal) => json<ModelCard>(`/v1/models/${encodeURIComponent(id)}`, { signal }),

  listSources: (signal?: AbortSignal) => json<{ items: DataSource[] }>('/v1/sources', { signal }),
  /** plan-system 3.2: the ClinVar file in use and any loaded beside it, with the difference. */
  clinvarSnapshots: (signal?: AbortSignal) => json<ClinvarSnapshots>('/v1/sources/clinvar', { signal }),

  createRun: (req: TileRequest, ttlDays: number, signal?: AbortSignal) =>
    json<RunCreated>('/v1/runs', post({ ...req, ttl_days: ttlDays }, signal)),

  getRun: (runId: string, token: string, signal?: AbortSignal) =>
    json<PredictionResult>(`/v1/runs/${encodeURIComponent(runId)}`, {
      headers: { 'X-Share-Token': token },
      signal,
    }),

  health: (signal?: AbortSignal) => json<Health>('/healthz', { signal }),

  /** plan-system 4.2: local admin status (counts and states only) and the registry reload. */
  adminStatus: (signal?: AbortSignal) => json<AdminStatus>('/v1/admin/status', { signal }),
  reloadRegistry: () => json<AdminStatus>('/v1/admin/registry/reload', { method: 'POST' }),

  /** Stateless export; nothing is stored on the server (POST /v1/export). */
  exportStateless: async (req: TileRequest, format: ExportFormat): Promise<Blob> =>
    (await send('/v1/export', post({ ...req, format }))).blob(),

  exportRun: async (runId: string, token: string, format: ExportFormat): Promise<Blob> =>
    (
      await send(`/v1/runs/${encodeURIComponent(runId)}/export?format=${format}`, {
        headers: { 'X-Share-Token': token },
      })
    ).blob(),
};

/**
 * Accounts (block D; only with DF_AUTH_MODE=accounts on the server). In the local mode every route but `me` and
 * `demo` answers 404, and `me` names the local operator. The session is an HttpOnly cookie the browser sends by
 * itself (same origin); nothing here stores a token, a password or an address.
 */
export const account = {
  me: (signal?: AbortSignal) => json<AuthMe>('/v1/auth/me', { signal }),
  demo: (signal?: AbortSignal) => json<DemoTiles>('/v1/demo', { signal }),
  register: (email: string, displayName: string, password: string) =>
    json<AuthAccepted>('/v1/auth/register', post({ email, display_name: displayName, password })),
  verify: async (token: string) => { await send('/v1/auth/verify', post({ token })); },
  login: (email: string, password: string) => json<AuthMe>('/v1/auth/login', post({ email, password })),
  logout: async () => { await send('/v1/auth/logout', { method: 'POST' }); },
  changePassword: async (currentPassword: string, newPassword: string) => {
    await send('/v1/auth/password', post({ current_password: currentPassword, new_password: newPassword }));
  },
  requestReset: (email: string) => json<AuthAccepted>('/v1/auth/password-reset', post({ email })),
  confirmReset: async (token: string, newPassword: string) => {
    await send('/v1/auth/password-reset/confirm', post({ token, new_password: newPassword }));
  },
  /** Without confirm the server answers 409 with what would be transferred or deleted, and deletes nothing. */
  deleteMe: async (password: string, confirm: boolean) => {
    await send(`/v1/auth/me?confirm=${confirm}`, jsonBody('DELETE', { password }));
  },
  usage: (signal?: AbortSignal) => json<QuotaUsage>('/v1/auth/usage', { signal }),
  invitations: (signal?: AbortSignal) => json<{ items: Invitation[] }>('/v1/auth/invitations', { signal }),
  answerInvitation: async (pid: string, decision: 'accept' | 'decline') => {
    await send(`/v1/auth/invitations/${id(pid)}/${decision}`, { method: 'POST' });
  },

  members: (pid: string, signal?: AbortSignal) => json<MemberList>(`/v1/projects/${id(pid)}/members`, { signal }),
  invite: (pid: string, email: string, role: 'editor' | 'viewer') =>
    json<AuthAccepted>(`/v1/projects/${id(pid)}/members`, post({ email, role })),
  changeRole: (pid: string, uid: string, role: 'editor' | 'viewer') =>
    json<Member>(`/v1/projects/${id(pid)}/members/${id(uid)}`, jsonBody('PATCH', { role })),
  removeMember: async (pid: string, uid: string) => {
    await send(`/v1/projects/${id(pid)}/members/${id(uid)}`, { method: 'DELETE' });
  },

  adminUsers: (offset = 0, limit = 50, signal?: AbortSignal, filter: { q?: string; state?: string; role?: string } = {}) =>
    json<AdminUserPage>(`/v1/admin/users?${pageQuery(offset, limit)}${filterQuery(filter)}`, { signal }),
  adminUpdateUser: (uid: string, body: { state?: 'active' | 'locked'; role?: 'researcher' | 'admin' }) =>
    json<AdminUser>(`/v1/admin/users/${id(uid)}`, jsonBody('PATCH', body)),
  adminSetQuota: (uid: string, limits: QuotaLimits) =>
    json<QuotaUsage>(`/v1/admin/users/${id(uid)}/quota`, jsonBody('PUT', limits)),
  adminResetCode: (uid: string) => json<ResetCode>(`/v1/admin/users/${id(uid)}/reset-code`, { method: 'POST' }),
  adminAudit: (offset = 0, limit = 50, signal?: AbortSignal, filter: { action?: string; days?: number } = {}) =>
    json<AuditPage>(`/v1/admin/audit?${pageQuery(offset, limit)}${filterQuery(filter)}`, { signal }),
  adminSessions: (offset = 0, limit = 50, signal?: AbortSignal) =>
    json<AdminSessionPage>(`/v1/admin/sessions?${pageQuery(offset, limit)}`, { signal }),
  adminRevokeSessions: (uid: string) => json<{ revoked: number }>(`/v1/admin/users/${id(uid)}/sessions`, { method: 'DELETE' }),
  adminUsage: (days = 14, signal?: AbortSignal) => json<AdminUsage>(`/v1/admin/usage?days=${days}`, { signal }),
  adminMail: (signal?: AbortSignal) => json<AdminMail>('/v1/admin/mail', { signal }),
  adminSettings: (signal?: AbortSignal) => json<InstanceSettings>('/v1/admin/settings', { signal }),
  adminSetSettings: (body: InstanceSettings) => json<InstanceSettings>('/v1/admin/settings', jsonBody('PUT', body)),
};
