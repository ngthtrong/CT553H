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
import { msg, tx } from '../i18n';

const REASON: Record<string, string> = {
  model_not_registered: msg('its model is not registered on this instance'),
  weights_hash_differs: msg('the same model id here has different weights, so the numbers would not be reproducible'),
  parent_missing: msg('the job or analysis it belongs to was not imported'),
  dataset_missing: msg('its dataset was not imported'),
  analysis_missing: msg('its analysis was not imported'),
  file_missing: msg('the package does not carry its uploaded file'),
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
              title={tx('Export “{name}” as a package', { name: projectName })}>
        {tx('Export project')}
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
      <Button icon={PackageOpen} onClick={() => setOpen(true)}>{tx('Import project')}</Button>
      <Dialog
        open={open}
        title={report ? tx('Project imported') : tx('Import a project package')}
        onClose={close}
        actions={report ? (
          <>
            <Button onClick={close}>{tx('Close')}</Button>
            <Button variant="primary" onClick={() => { const id = report.project.project_id; close(); navigate(`/projects/${id}`); }}>
              {tx('Open the new project')}
            </Button>
          </>
        ) : (
          <>
            <Button onClick={close}>{tx('Cancel')}</Button>
            <Button variant="primary" busy={run.isPending} disabled={!file} onClick={() => run.mutate()}>
              {tx('Import')}
            </Button>
          </>
        )}
      >
        {report ? (
          <div data-testid="package-import-report">
            <Banner tone="info" title={tx('A new project was created')}>
              {tx('Nothing existing was changed: the package was read into the new project')}
              {' '}<strong>{report.project.name}</strong>{tx(', and every identifier was generated here.')}
            </Banner>
            <dl className="kv">
              <dt>{tx('Saved analyses')}</dt><dd className="num">{report.imported.analyses}</dd>
              <dt>{tx('Jobs')}</dt><dd className="num">{report.imported.jobs} ({tx('{n} items', { n: report.imported.job_items })})</dd>
              <dt>{tx('Datasets')}</dt><dd className="num">{report.imported.datasets} ({tx('{n} observations', { n: report.imported.observations })})</dd>
              <dt>{tx('Comparisons')}</dt><dd className="num">{report.imported.comparisons + report.imported.model_comparisons}</dd>
              <dt>{tx('Written on schema')}</dt><dd><code>{report.package.schema_revision}</code></dd>
              <dt>{tx('Written by code')}</dt><dd><code>{report.package.code_version}</code></dd>
            </dl>
            {report.skipped.length > 0 ? (
              <Banner tone="warn" title={tx('{n} item(s) could not be imported', { n: report.skipped.length })}>
                <ul>
                  {report.skipped.map((sk, i) => (
                    <li key={i}>
                      {sk.kind}{sk.label ? ` “${sk.label}”` : ''}: {tx(REASON[sk.reason] ?? sk.reason)}
                      {sk.detail ? ` — ${sk.detail}` : ''}
                    </li>
                  ))}
                </ul>
              </Banner>
            ) : (
              <p className="muted">{tx('Everything the package held was imported.')}</p>
            )}
          </div>
        ) : (
          <>
            <p className="muted">
              {tx('A package is the')}{' '}<code>{tx('.zip')}</code>{' '}{tx('another installation of this application exported. It carries the project, its saved analyses with their numbers and provenance, its jobs, its committed datasets with the original files, and its comparisons — but')}{' '}<strong>{tx('no model weights')}</strong>{tx(': this instance checks that it holds the same model and rebuilds the weights with its own ETL.')}
            </p>
            <p className="muted">
              {tx('Importing')}{' '}<strong>{tx('always creates a new project')}</strong>{tx('. Nothing here is merged or overwritten. A package whose manifest does not match its contents, or that was written on another database schema, is refused.')}
            </p>
            <label className="field">
              <span className="field__label">{tx('Package file')}</span>
              <input ref={input} type="file" accept=".zip,application/zip" aria-label={tx('Package file')}
                     onChange={(e) => { setFile(e.target.files?.[0] ?? null); run.reset(); }} />
            </label>
            {run.isError && <ErrorBanner error={run.error} onRetry={() => run.mutate()} />}
          </>
        )}
      </Dialog>
    </>
  );
}
