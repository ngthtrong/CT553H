import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Download } from 'lucide-react';
import { account } from '../../api/client';
import type { AuditPage as Page } from '../../api/types';
import { Button, TableScroll } from '../../components/ui';
import { fmtDateTime } from '../../lib/format';
import { useDocumentTitle } from '../../lib/hooks';
import { msg, useT } from '../../i18n';
import { Async, PageHead, ServerPager } from '../common';

const PAGE = 50;
const ACTIONS = ['registered', 'email_verified', 'login', 'login_failed', 'login_locked', 'logout', 'password_changed', 'password_reset_requested', 'password_reset', 'user_locked', 'user_unlocked', 'role_changed', 'quota_changed', 'reset_code_issued', 'sessions_revoked', 'setting_changed', 'registry_reloaded', 'member_invited', 'member_joined', 'member_left', 'project_deleted', 'account_deleted'];

const csvCell = (v: string) => (/^[=+\-@\t\r]/.test(v) ? `'${v}` : v).replace(/"/g, '""');
function download(items: Page['items'], name: string) {
  const rows = [['event_id', 'at', 'actor_id', 'action', 'target_id', 'detail'], ...items.map((e) => [String(e.event_id), e.at, e.actor_id ?? '', e.action, e.target_id ?? '', e.detail ? JSON.stringify(e.detail) : ''])];
  const csv = rows.map((r) => r.map((c) => `"${csvCell(c)}"`).join(',')).join('\n') + '\n';
  const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
  const a = document.createElement('a');
  a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

/** FR-87: ids, actions and times — never content, a password, a token or an address. The CSV holds the rows on screen. */
export function AuditPage() {
  useDocumentTitle(msg('Audit log'));
  const t = useT();
  const [offset, setOffset] = useState(0);
  const [action, setAction] = useState('');
  const [days, setDays] = useState('');
  const q = useQuery({
    queryKey: ['admin-audit', offset, action, days],
    queryFn: ({ signal }) => account.adminAudit(offset, PAGE, signal, { action, days: days ? Number(days) : undefined }),
    retry: false, placeholderData: (p) => p,
  });
  const reset = (fn: (v: string) => void) => (e: { target: { value: string } }) => { fn(e.target.value); setOffset(0); };
  return (
    <div className="stack">
      <PageHead title={t('Audit log')} lead={t('What was done, by which account and when. Newest first.')}
        actions={<Button icon={Download} disabled={!q.data || q.data.items.length === 0} onClick={() => q.data && download(q.data.items, `audit-${new Date().toISOString().slice(0, 10)}.csv`)}>{t('Export this page as CSV')}</Button>} />
      <div className="admin-filters row" role="search" aria-label={t('Filter the audit log')}>
        <label className="ui-field">
          <span className="ui-field__label">{t('Event')}</span>
          <select className="ui-select" value={action} onChange={reset(setAction)}>
            <option value="">{t('Any event')}</option>
            {ACTIONS.map((a) => <option key={a} value={a}>{a}</option>)}
          </select>
        </label>
        <label className="ui-field">
          <span className="ui-field__label">{t('Period')}</span>
          <select className="ui-select" value={days} onChange={reset(setDays)}>
            <option value="">{t('All time')}</option>
            <option value="1">{t('Last 24 hours')}</option>
            <option value="7">{t('Last 7 days')}</option>
            <option value="30">{t('Last 30 days')}</option>
          </select>
        </label>
      </div>
      <Async q={q} lines={4}>
        {(d) => (
          <>
            <TableScroll label={t('{name}, scrollable', { name: t('Audit log') })}>
              <table className="data" data-testid="admin-audit"><caption className="visually-hidden">{t('Audit log')}</caption>
                <thead><tr><th scope="col">{t('When')}</th><th scope="col">{t('Event')}</th><th scope="col">{t('By')}</th><th scope="col">{t('On')}</th></tr></thead>
                <tbody>
                  {d.items.map((e) => (
                    <tr key={e.event_id}><td>{fmtDateTime(e.at)}</td><td><code>{e.action}</code></td><td className="mono">{e.actor_id ? e.actor_id.slice(0, 8) : '—'}</td><td className="mono">{e.target_id ? e.target_id.slice(0, 8) : '—'}</td></tr>
                  ))}
                  {d.items.length === 0 && <tr><td colSpan={4} className="muted">{t('No entry matches.')}</td></tr>}
                </tbody>
              </table>
            </TableScroll>
            <ServerPager offset={d.offset} limit={PAGE} total={d.total} onOffset={setOffset} caption={t('Audit log')} />
          </>
        )}
      </Async>
    </div>
  );
}
