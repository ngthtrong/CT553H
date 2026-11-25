import { useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { PackageOpen, Package as PackageIcon } from 'lucide-react';
import { workspace } from '../api/client';
import type { PackageImportReport } from '../api/types';
import { saveBlob } from '../lib/download';
import { todayStamp } from '../lib/format';
import { ErrorBanner } from './ErrorBanner';
import { Banner, Button, Dialog } from './ui';

const REASON: Record<string, string> = {
  model_not_registered: 'its model is not registered on this instance',
  weights_hash_differs: 'the same model id here has different weights, so the numbers would not be reproducible',
  parent_missing: 'the job or analysis it belongs to was not imported',
  dataset_missing: 'its dataset was not imported',
  analysis_missing: 'its analysis was not imported',
  file_missing: 'the package does not carry its uploaded file',
};

/** plan-system 3.6: export one project as a package. The file holds no model weights. */
export function ExportProjectPackage({ projectId, projectName }: { projectId: string; projectName: string }) {
  const save = useMutation({
    mutationFn: async () => {
      const blob = await workspace.exportProjectPackage(projectId);
      saveBlob(blob, `degron-footprint_project-${projectId.slice(0, 8)}_${todayStamp()}.zip`);
    },
  });
  return (
    <>
      <Button icon={PackageIcon} busy={save.isPending} onClick={() => save.mutate()}
              title={`Export “${projectName}” as a package`}>
        Export project
      </Button>
      {save.isError && <ErrorBanner error={save.error} onRetry={() => save.mutate()} />}
    </>
  );
}

/** plan-system 3.6: read a package into a **new** project. Nothing existing is merged or overwritten. */
export function ImportProjectPackage() {
  const [open, setOpen] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [report, setReport] = useState<PackageImportReport | null>(null);
  const input = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();
  const qc = useQueryClient();

  const run = useMutation({
    mutationFn: () => workspace.importProjectPackage(file!),
    onSuccess: (r) => {
      setReport(r);
      void qc.invalidateQueries({ queryKey: ['projects'] });
    },
  });

  function close() {
    setOpen(false);
    setFile(null);
    setReport(null);
    run.reset();
  }

  return (
    <>
      <Button icon={PackageOpen} onClick={() => setOpen(true)}>Import project</Button>
      <Dialog
        open={open}
        title={report ? 'Project imported' : 'Import a project package'}
        onClose={close}
        actions={report ? (
          <>
            <Button onClick={close}>Close</Button>
            <Button variant="primary" onClick={() => { const id = report.project.project_id; close(); navigate(`/projects/${id}`); }}>
              Open the new project
            </Button>
          </>
        ) : (
          <>
            <Button onClick={close}>Cancel</Button>
            <Button variant="primary" busy={run.isPending} disabled={!file} onClick={() => run.mutate()}>
              Import
            </Button>
          </>
        )}
      >
        {report ? (
          <div data-testid="package-import-report">
            <Banner tone="info" title="A new project was created">
              Nothing existing was changed: the package was read into the new project
              {' '}<strong>{report.project.name}</strong>, and every identifier was generated here.
            </Banner>
            <dl className="kv">
              <dt>Saved analyses</dt><dd className="num">{report.imported.analyses}</dd>
              <dt>Jobs</dt><dd className="num">{report.imported.jobs} ({report.imported.job_items} items)</dd>
              <dt>Datasets</dt><dd className="num">{report.imported.datasets} ({report.imported.observations} observations)</dd>
              <dt>Comparisons</dt><dd className="num">{report.imported.comparisons + report.imported.model_comparisons}</dd>
              <dt>Written on schema</dt><dd><code>{report.package.schema_revision}</code></dd>
              <dt>Written by code</dt><dd><code>{report.package.code_version}</code></dd>
            </dl>
            {report.skipped.length > 0 ? (
              <Banner tone="warn" title={`${report.skipped.length} item(s) could not be imported`}>
                <ul>
                  {report.skipped.map((sk, i) => (
                    <li key={i}>
                      {sk.kind}{sk.label ? ` “${sk.label}”` : ''}: {REASON[sk.reason] ?? sk.reason}
                      {sk.detail ? ` — ${sk.detail}` : ''}
                    </li>
                  ))}
                </ul>
              </Banner>
            ) : (
              <p className="muted">Everything the package held was imported.</p>
            )}
          </div>
        ) : (
          <>
            <p className="muted">
              A package is the <code>.zip</code> another installation of this application exported. It carries the
              project, its saved analyses with their numbers and provenance, its jobs, its committed datasets with the
              original files, and its comparisons — but <strong>no model weights</strong>: this instance checks that it
              holds the same model and rebuilds the weights with its own ETL.
            </p>
            <p className="muted">
              Importing <strong>always creates a new project</strong>. Nothing here is merged or overwritten. A package
              whose manifest does not match its contents, or that was written on another database schema, is refused.
            </p>
            <label className="field">
              <span className="field__label">Package file</span>
              <input ref={input} type="file" accept=".zip,application/zip" aria-label="Package file"
                     onChange={(e) => { setFile(e.target.files?.[0] ?? null); run.reset(); }} />
            </label>
            {run.isError && <ErrorBanner error={run.error} onRetry={() => run.mutate()} />}
          </>
        )}
      </Dialog>
    </>
  );
}
