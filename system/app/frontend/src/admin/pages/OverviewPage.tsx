import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { api, account } from '../../api/client';
import type { AdminStatus } from '../../api/types';
import { Banner, StatusPill } from '../../components/ui';
import { fmtDateTime } from '../../lib/format';
import { isAccounts, useMe } from '../../lib/auth';
import { useDocumentTitle } from '../../lib/hooks';
import { msg, useT } from '../../i18n';
import { Async, MB, PageHead, Tile } from '../common';

type Models = { default_model_id: string | null; loaded: { model_id: string; weights_sha256: string }[]; not_loaded: { model_id: string; reason: string }[] };
type Workers = { alive: number; warning?: string };
type Queue = { items_pending: number; items_running: number; oldest_open_job_seconds: number | null };

/** What needs attention first, then the state of each part. Counts and states only. */
export function OverviewPage() {
  useDocumentTitle(msg('Overview'));
  const t = useT();
  const accounts = isAccounts(useMe().data);
  const status = useQuery({ queryKey: ['admin-status'], queryFn: ({ signal }) => api.adminStatus(signal), retry: false, refetchInterval: 10_000 });
  const mail = useQuery({ queryKey: ['admin-mail'], queryFn: ({ signal }) => account.adminMail(signal), retry: false, refetchInterval: 30_000, enabled: accounts });
  const usage = useQuery({ queryKey: ['admin-usage', 1], queryFn: ({ signal }) => account.adminUsage(1, signal), retry: false, enabled: accounts });
  const audit = useQuery({ queryKey: ['admin-audit', 'recent'], queryFn: ({ signal }) => account.adminAudit(0, 6, signal), retry: false, enabled: accounts });

  return (
    <div className="stack" data-testid="admin-page">
      <PageHead title={t('Overview')} lead={t('Counts and states of this installation; no sequence or imported value is shown. Refreshes every 10 s.')} />
      <Async q={status} lines={6} label={t('Loading the status')}>
        {(s: AdminStatus) => {
          const models = s.models as Models;
          const workers = s.workers as Workers;
          const queue = s.queue as Queue;
          const storage = s.storage as { database_bytes: number | null; workspace: { bytes: number; files: number } };
          const notes: { tone: 'warn' | 'danger'; title: string; body: string }[] = [];
          if (workers.warning) notes.push({ tone: 'warn', title: t('No worker'), body: workers.warning });
          if (models.not_loaded.length > 0) notes.push({ tone: 'warn', title: t('A model is not serving'), body: models.not_loaded.map((m) => `${m.model_id}: ${m.reason}`).join('; ') });
          if (mail.data && mail.data.stuck > 0) notes.push({ tone: 'danger', title: t('E-mail is stuck'), body: t('{n} messages failed five times and will not be retried.', { n: mail.data.stuck }) });
          if (mail.data && mail.data.backend === 'outbox' && mail.data.waiting > 0) notes.push({ tone: 'warn', title: t('E-mail is not being sent'), body: t('The mail back end is the database outbox, so {n} queued messages stay there. Set DF_MAIL_BACKEND=smtp to send them.', { n: mail.data.waiting }) });
          return (
            <>
              {notes.length > 0 && (
                <div className="stack" data-testid="admin-attention">
                  {notes.map((n) => <Banner key={n.title} tone={n.tone} title={n.title}>{n.body}</Banner>)}
                </div>
              )}
              <div className="admin-tiles">
                <Tile label={t('Serving model')} tone={models.not_loaded.length > 0 ? 'warn' : 'ok'}
                  note={<Link to="/admin/models">{t('Models')}</Link>}>
                  <code>{models.default_model_id ?? t('none')}</code>
                </Tile>
                <Tile label={t('Workers and queue')} tone={workers.alive === 0 ? 'bad' : 'ok'} note={<Link to="/admin/jobs">{t('Jobs & workers')}</Link>}>
                  <span className="num">{t('{n} alive', { n: workers.alive })}</span>
                  <span className="muted"> · {t('{pending} pending, {running} running', { pending: queue.items_pending, running: queue.items_running })}</span>
                </Tile>
                {accounts && (
                  <Tile label={t('E-mail')} tone={mail.data && (mail.data.stuck > 0 || mail.data.backend === 'outbox') ? 'warn' : 'ok'}
                    note={mail.data ? t('{sent} sent in 24 h · back end {backend}', { sent: mail.data.sent_24h, backend: mail.data.backend }) : undefined}>
                    {mail.isPending ? '…' : mail.data ? <span className="num">{t('{n} waiting', { n: mail.data.waiting })}</span> : '—'}
                  </Tile>
                )}
                {accounts && (
                  <Tile label={t('Accounts')} note={<Link to="/admin/accounts">{t('Accounts')}</Link>}>
                    {usage.data ? (
                      <>
                        <span className="num">{usage.data.accounts.by_state.active ?? 0} {t('active')}</span>
                        <span className="muted"> · {usage.data.accounts.by_state.locked ?? 0} {t('locked')} · {t('cap')} {usage.data.accounts.cap}</span>
                      </>
                    ) : '…'}
                  </Tile>
                )}
                <Tile label={t('Storage')}>
                  <span className="num">{MB(storage.database_bytes)}</span>
                  <span className="muted"> · {t('{size} in {n} files', { size: MB(storage.workspace.bytes), n: storage.workspace.files })}</span>
                </Tile>
              </div>
            </>
          );
        }}
      </Async>
      {accounts && (
        <section aria-labelledby="adm-recent">
          <h2 id="adm-recent">{t('Recent events')}</h2>
          <Async q={audit} lines={3}>
            {(a) => (
              <>
                <ul className="admin-events" data-testid="admin-recent">
                  {a.items.map((e) => (
                    <li key={e.event_id}><time dateTime={e.at}>{fmtDateTime(e.at)}</time> <code>{e.action}</code></li>
                  ))}
                  {a.items.length === 0 && <li className="muted">{t('Nothing recorded yet.')}</li>}
                </ul>
                <p><Link to="/admin/audit">{t('Audit log')}</Link></p>
              </>
            )}
          </Async>
        </section>
      )}
      <StatusLegend />
    </div>
  );
}

function StatusLegend() {
  const t = useT();
  return (
    <p className="muted admin-legend">
      <StatusPill status="completed" label={t('ok')} /> {t('as expected')} · <StatusPill status="pending" label={t('watch')} /> {t('needs a look')} · <StatusPill status="failed" label={t('act')} /> {t('needs action')}
    </p>
  );
}
