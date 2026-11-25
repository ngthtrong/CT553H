import { useId, useState } from 'react';
import { api, workspace } from '../api/client';
import { ApiError } from '../api/errors';
import type { ExportFormat, Provenance, TileRequest } from '../api/types';
import { exportFileName, saveBlob } from '../lib/download';
import { Explain } from './Explain';

interface Props {
  /** The request that produced the result. Null on a shared page, which exports by run id. */
  request: TileRequest | null;
  shared?: { runId: string; token: string };
  /** A saved analysis exports from its stored snapshot (api-spec §8). */
  saved?: { analysisId: string };
  provenance: Provenance;
  /** Called with the underlying error, for example to log it without the input. */
  onError?: (e: unknown) => void;
}

/**
 * CSV/JSON download (FR-12, FR-13). A failure never removes the result (FR-23).
 * Creating a share link (FR-20) is retired in v0.2 and is no longer offered; a legacy shared page still exports by run id.
 */
export function ExportMenu({ request, shared, saved, provenance, onError }: Props) {
  const id = useId();
  const [busy, setBusy] = useState<ExportFormat | null>(null);
  const [message, setMessage] = useState<{ kind: 'ok' | 'error'; text: string } | null>(null);

  async function download(format: ExportFormat) {
    setBusy(format);
    setMessage(null);
    try {
      let blob: Blob;
      if (saved) blob = await workspace.exportAnalysis(saved.analysisId, format);
      else if (shared) blob = await api.exportRun(shared.runId, shared.token, format);
      else if (request) blob = await api.exportStateless(request, format);
      else throw new ApiError({ status: 0, code: 'BAD_RESPONSE', message: 'There is nothing to export.' });
      const name = exportFileName(provenance.model_id, request, null, format);
      saveBlob(blob, name);
      setMessage({ kind: 'ok', text: `Downloaded ${name}.` });
    } catch (e) {
      onError?.(e);
      setMessage({ kind: 'error', text: 'The file could not be created. Your result is still here.' });
    } finally {
      setBusy(null);
    }
  }

  return (
    <section aria-labelledby={`${id}-h`} className="card">
      <h2 id={`${id}-h`} style={{ marginTop: 0 }}>Export</h2>
      <div className="row">
        <button type="button" onClick={() => void download('csv')} disabled={busy !== null}>Export CSV</button>
        <button type="button" onClick={() => void download('json')} disabled={busy !== null}>Export JSON</button>
        {saved && (
          <a className="button-link" href={workspace.reportUrl(saved.analysisId)} target="_blank" rel="noopener noreferrer" data-testid="report-link">
            Report (HTML, print to PDF)<span className="visually-hidden"> (opens in a new tab)</span>
          </a>
        )}
      </div>
      <p className="muted" style={{ margin: '0.25rem 0' }}>
        <Explain testId="export-explain" label="What a file contains">
          Files contain the model version, data sources, domain status and the disclaimer.{' '}
          {saved ? 'They are written from the saved snapshot, not recomputed.' : 'Nothing is stored on the server for an export.'}
        </Explain>
      </p>
      {message && (
        <div
          className={message.kind === 'error' ? 'banner danger' : 'banner'}
          role={message.kind === 'error' ? 'alert' : 'status'}
          data-testid="export-message"
        >
          {message.text}
        </div>
      )}
    </section>
  );
}
