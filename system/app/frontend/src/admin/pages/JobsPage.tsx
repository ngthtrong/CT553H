import { useQuery } from '@tanstack/react-query';
import { api } from '../../api/client';
import type { AdminStatus } from '../../api/types';
import { StatusPill, TableScroll } from '../../components/ui';
import { fmtDateTime } from '../../lib/format';
import { useDocumentTitle } from '../../lib/hooks';
import { msg, useT } from '../../i18n';
import { Async, MB, PageHead } from '../common';

type Workers = { alive: number; alive_after_seconds: number; warning?: string; recent: { owner: string; alive: boolean; last_seen_at: string | null; stopped_at: string | null; items_done: number }[] };
type Queue = { jobs_by_state: Record<string, number>; items_pending: number; items_running: number; oldest_open_job_seconds: number | null };

export function JobsPage() {
  useDocumentTitle(msg('Jobs & workers'));
  const t = useT();
  const q = useQuery({ queryKey: ['admin-status'], queryFn: ({ signal }) => api.adminStatus(signal), retry: false, refetchInterval: 10_000 });
  return (
    <div className="stack">
      <PageHead title={t('Jobs & workers')} lead={t('The queue and the workers that drain it. States and counts only; no job input is shown.')} />
      <Async q={q} lines={6}>
        {(s: AdminStatus) => {
          const workers = s.workers as Workers;
          const queue = s.queue as Queue;
          const cache = s.cache as Record<string, number | string>;
          const storage = s.storage as { database_bytes: number | null; workspace: { bytes: number; files: number } };
          const etl = s.etl as { status: string; finished_at: string | null; git_commit: string } | null;
          return (
            <>
              <section aria-labelledby="adm-work"><h2 id="adm-work">{t('Workers and queue')}</h2>
                <dl className="kv panel" data-testid="admin-queue">
                  <dt>{t('Workers alive')}</dt><dd className="num">{workers.alive} ({t('reported within')} {workers.alive_after_seconds} s)</dd>
                  <dt>{t('Items pending / running')}</dt><dd className="num">{queue.items_pending} / {queue.items_running}</dd>
                  <dt>{t('Jobs by state')}</dt><dd>{Object.entries(queue.jobs_by_state).map(([k, v]) => `${t(k)} ${v}`).join(', ') || t('none')}</dd>
                  <dt>{t('Oldest open job')}</dt><dd>{queue.oldest_open_job_seconds === null ? '—' : `${queue.oldest_open_job_seconds} s`}</dd>
                </dl>
                {workers.recent.length > 0 && (
                  <TableScroll label={t('{name}, scrollable', { name: t('Recent workers') })}>
                    <table className="data" data-testid="admin-workers"><caption className="visually-hidden">{t('Recent workers')}</caption>
                      <thead><tr><th scope="col">{t('Worker')}</th><th scope="col">{t('State')}</th><th scope="col">{t('Last report')}</th><th scope="col" className="num">{t('Items done')}</th></tr></thead>
                      <tbody>{workers.recent.map((w) => <tr key={w.owner}><td className="mono">{w.owner}</td><td><StatusPill status={w.alive ? 'running' : 'cancelled'} label={t(w.alive ? 'alive' : w.stopped_at ? 'stopped' : 'silent')} /></td><td>{w.last_seen_at ? fmtDateTime(w.last_seen_at) : '—'}</td><td className="num">{w.items_done}</td></tr>)}</tbody>
                    </table>
                  </TableScroll>
                )}
              </section>
              <section aria-labelledby="adm-store"><h2 id="adm-store">{t('Cache, storage and reference data')}</h2>
                <dl className="kv panel">
                  <dt>{t('Prediction cache')}</dt><dd>{t(String(cache.mode))} · {cache.entries} {t('entries · hits')} {cache.hits} {t('/ misses')} {cache.misses}</dd>
                  <dt>{t('Database')}</dt><dd>{MB(storage.database_bytes)}</dd>
                  <dt>{t('Project files')}</dt><dd>{t('{size} in {n} files', { size: MB(storage.workspace.bytes), n: storage.workspace.files })}</dd>
                  <dt>{t('Last ETL')}</dt><dd>{etl ? `${t(etl.status)}${etl.finished_at ? `, ${fmtDateTime(etl.finished_at)}` : ''} · ${t('commit {rev}', { rev: etl.git_commit === 'unknown' ? t('unknown') : etl.git_commit })}` : t('no record')}</dd>
                </dl>
                <p className="muted">{t('The reference data are loaded with')} <code>{t('make docker-etl')}</code> {t('and backed up with')} <code>{t('make backup')}</code>{t('; there is no ETL or delete action on this page.')}</p>
              </section>
              <p className="muted">{t('Schema')} {s.schema_revision ?? t('unknown')} {t('· code')} {s.code_version}.</p>
            </>
          );
        }}
      </Async>
    </div>
  );
}
