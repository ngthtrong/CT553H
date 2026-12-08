import { useState, type FormEvent } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { account } from '../../api/client';
import type { AdminUser, QuotaLimits } from '../../api/types';
import { ErrorBanner } from '../../components/ErrorBanner';
import { Banner, Button, Dialog, Field, StatusPill, TableScroll } from '../../components/ui';
import { fmtDateTime } from '../../lib/format';
import { useDebounced, useDocumentTitle } from '../../lib/hooks';
import { msg, useT } from '../../i18n';
import { Async, MB, PageHead, ServerPager } from '../common';

const STATE_LABEL: Record<string, string> = { active: msg('Active'), locked: msg('Locked'), pending: msg('Not confirmed'), deleting: msg('Being deleted') };
const ROLE_LABEL: Record<string, string> = { admin: msg('Administrator'), researcher: msg('Researcher') };
export const QUOTA_FIELDS: { key: keyof QuotaLimits; label: string }[] = [
  { key: 'max_projects', label: msg('Projects owned') },
  { key: 'max_jobs_per_day', label: msg('Jobs per day') },
  { key: 'max_items_per_job', label: msg('Items per job') },
  { key: 'max_storage_bytes', label: msg('Storage (bytes)') },
];
const PAGE = 25;

function QuotaDialog({ user, onClose }: { user: AdminUser; onClose: () => void }) {
  const t = useT();
  const qc = useQueryClient();
  const [values, setValues] = useState<Record<string, string>>({});
  const save = useMutation({
    mutationFn: () => account.adminSetQuota(user.user_id, Object.fromEntries(QUOTA_FIELDS.map(({ key }) => {
      const v = (values[key] ?? '').trim();
      return [key, v === '' ? null : Number(v)];
    })) as QuotaLimits),
    onSuccess: () => { void qc.invalidateQueries({ queryKey: ['admin-users'] }); onClose(); },
  });
  const bad = QUOTA_FIELDS.find(({ key }) => (values[key] ?? '').trim() !== '' && !/^\d+$/.test((values[key] ?? '').trim()));
  const submit = (e: FormEvent) => { e.preventDefault(); if (!bad) save.mutate(); };
  return (
    <Dialog open title={t('Limits of {name}', { name: user.display_name })} onClose={onClose}
      actions={<><Button variant="primary" type="submit" form="quota-form" busy={save.isPending}>{t('Save limits')}</Button><Button onClick={onClose}>{t('Cancel')}</Button></>}>
      <form id="quota-form" onSubmit={submit} noValidate className="stack">
        <p className="muted">{t('Leave a field empty to use the instance default.')}</p>
        {save.isError && <ErrorBanner error={save.error} />}
        {QUOTA_FIELDS.map(({ key, label }) => (
          <Field key={key} label={t(label)} error={bad?.key === key ? t('Use a whole number, or leave it empty.') : null}>
            {({ id, describedBy, invalid }) => <input id={id} name={key} inputMode="numeric" value={values[key] ?? ''} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setValues((v) => ({ ...v, [key]: e.target.value }))} />}
          </Field>
        ))}
      </form>
    </Dialog>
  );
}

/** UC-16, FR-85: accounts with state, role and counts; lock, role, limits and one-time reset code. Never a project's contents. */
export function AccountsPage() {
  useDocumentTitle(msg('Accounts'));
  const t = useT();
  const qc = useQueryClient();
  const [text, setText] = useState('');
  const [state, setState] = useState('');
  const [role, setRole] = useState('');
  const [offset, setOffset] = useState(0);
  const needle = useDebounced(text.trim(), 250);
  const users = useQuery({
    queryKey: ['admin-users', offset, needle, state, role],
    queryFn: ({ signal }) => account.adminUsers(offset, PAGE, signal, { q: needle, state, role }),
    retry: false,
    placeholderData: (prev) => prev,
  });
  const update = useMutation({
    mutationFn: ({ uid, body }: { uid: string; body: { state?: 'active' | 'locked'; role?: 'researcher' | 'admin' } }) => account.adminUpdateUser(uid, body),
    onSuccess: () => { void qc.invalidateQueries({ queryKey: ['admin-users'] }); void qc.invalidateQueries({ queryKey: ['admin-audit'] }); },
  });
  const code = useMutation({ mutationFn: (uid: string) => account.adminResetCode(uid) });
  const [quotaFor, setQuotaFor] = useState<AdminUser | null>(null);
  const filters = (fn: (v: string) => void) => (e: { target: { value: string } }) => { fn(e.target.value); setOffset(0); };
  return (
    <div className="stack" data-testid="admin-users">
      <PageHead title={t('Accounts')} lead={t('Who has an account, in what state and with what use. Counts only; a project’s contents are never shown here.')} />
      <div className="admin-filters row" role="search" aria-label={t('Filter accounts')}>
        <Field label={t('Find an account')}>
          {({ id }) => <input id={id} type="search" value={text} placeholder={t('Name or address contains…')} onChange={filters(setText)} />}
        </Field>
        <label className="ui-field">
          <span className="ui-field__label">{t('State')}</span>
          <select className="ui-select" value={state} onChange={filters(setState)}>
            <option value="">{t('Any state')}</option>
            {Object.entries(STATE_LABEL).map(([k, v]) => <option key={k} value={k}>{t(v)}</option>)}
          </select>
        </label>
        <label className="ui-field">
          <span className="ui-field__label">{t('Role')}</span>
          <select className="ui-select" value={role} onChange={filters(setRole)}>
            <option value="">{t('Any role')}</option>
            {Object.entries(ROLE_LABEL).map(([k, v]) => <option key={k} value={k}>{t(v)}</option>)}
          </select>
        </label>
      </div>
      {update.isError && <ErrorBanner error={update.error} />}
      {code.isError && <ErrorBanner error={code.error} />}
      {code.isSuccess && (
        <Banner tone="warn" live title={t('One-time reset code')}>
          {t('Give this code to the person by a trusted channel; it is shown only now and expires {when}. They enter it on the reset page as the link token.', { when: fmtDateTime(code.data.expires_at) })}{' '}
          <code data-testid="reset-code">{code.data.token}</code>
        </Banner>
      )}
      <Async q={users} lines={4}>
        {(d) => (
          <>
            <TableScroll label={t('{name}, scrollable', { name: t('Accounts') })}>
              <table className="data"><caption className="visually-hidden">{t('Accounts')}</caption>
                <thead><tr><th scope="col">{t('Name')}</th><th scope="col">{t('State')}</th><th scope="col">{t('Role')}</th><th scope="col" className="num">{t('Projects')}</th><th scope="col" className="num">{t('Jobs today')}</th><th scope="col" className="num">{t('Stored files')}</th><th scope="col">{t('Last seen')}</th><th scope="col"><span className="visually-hidden">{t('Actions')}</span></th></tr></thead>
                <tbody>
                  {d.items.map((u) => {
                    // A-1 (5 Dec 2026): the visible word stays the start of the name (WCAG 2.5.3); the address follows it.
                    const named = (label: string) => t('{action}: {who}', { action: label, who: u.email });
                    return (
                      <tr key={u.user_id}>
                        <th scope="row">{u.display_name}<br /><span className="muted">{u.email}</span></th>
                        <td><StatusPill status={u.state === 'active' ? 'completed' : u.state === 'locked' ? 'failed' : 'pending'} label={t(STATE_LABEL[u.state] ?? u.state)} /></td>
                        <td>{t(ROLE_LABEL[u.role] ?? u.role)}</td>
                        <td className="num">{u.projects_owned}</td>
                        <td className="num">{u.jobs_today}</td>
                        <td className="num">{MB(u.storage_bytes)}</td>
                        <td>{u.last_seen_at ? fmtDateTime(u.last_seen_at) : '—'}</td>
                        <td>
                          <div className="admin-actions">
                            {u.state === 'active' && <Button variant="ghost" aria-label={named(t('Lock'))} onClick={() => update.mutate({ uid: u.user_id, body: { state: 'locked' } })}>{t('Lock')}</Button>}
                            {u.state === 'locked' && <Button variant="ghost" aria-label={named(t('Unlock'))} onClick={() => update.mutate({ uid: u.user_id, body: { state: 'active' } })}>{t('Unlock')}</Button>}
                            {(u.state === 'active' || u.state === 'locked') && (() => {
                              const label = u.role === 'admin' ? t('Make researcher') : t('Make administrator');
                              return <Button variant="ghost" aria-label={named(label)} onClick={() => update.mutate({ uid: u.user_id, body: { role: u.role === 'admin' ? 'researcher' : 'admin' } })}>{label}</Button>;
                            })()}
                            <Button variant="ghost" aria-label={named(t('Limits'))} onClick={() => setQuotaFor(u)}>{t('Limits')}</Button>
                            {u.state === 'active' && <Button variant="ghost" aria-label={named(t('Reset code'))} onClick={() => code.mutate(u.user_id)}>{t('Reset code')}</Button>}
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                  {d.items.length === 0 && <tr><td colSpan={8} className="muted">{t('No account matches.')}</td></tr>}
                </tbody>
              </table>
            </TableScroll>
            <ServerPager offset={d.offset} limit={PAGE} total={d.total} onOffset={setOffset} caption={t('Accounts')} />
          </>
        )}
      </Async>
      {quotaFor && <QuotaDialog user={quotaFor} onClose={() => setQuotaFor(null)} />}
    </div>
  );
}
