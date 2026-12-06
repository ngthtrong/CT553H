import { useState, type FormEvent } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { account } from '../api/client';
import type { AdminUser, InstanceSettings, QuotaLimits } from '../api/types';
import { fmtDateTime } from '../lib/format';
import { msg, tx, useT } from '../i18n';
import { ErrorBanner } from './ErrorBanner';
import { Banner, Button, Dialog, Field, Skeleton, StatusPill, TableScroll } from './ui';

/**
 * UC-16, UC-17, FR-85 (block D): user administration in the accounts mode. Counts and states only — never a
 * project's contents. Changing the serving model is deliberately absent (CON-9). The API checks the role itself;
 * the public entry point refuses /v1/admin* altogether, so this page is reached through the server's loopback.
 */
const STATE_LABEL: Record<string, string> = { active: msg('Active'), locked: msg('Locked'), pending: msg('Not confirmed'), deleting: msg('Being deleted') };
const ROLE_LABEL: Record<string, string> = { admin: msg('Administrator'), researcher: msg('Researcher') };
const MB = (b: number) => `${(b / 1e6).toFixed(1)} MB`;
const QUOTA_FIELDS: { key: keyof QuotaLimits; label: string }[] = [
  { key: 'max_projects', label: msg('Projects owned') },
  { key: 'max_jobs_per_day', label: msg('Jobs per day') },
  { key: 'max_items_per_job', label: msg('Items per job') },
  { key: 'max_storage_bytes', label: msg('Storage (bytes)') },
];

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
    <Dialog open title={tx('Limits of {name}', { name: user.display_name })} onClose={onClose}
      actions={<><Button variant="primary" type="submit" form="quota-form" busy={save.isPending}>{t('Save limits')}</Button><Button onClick={onClose}>{t('Cancel')}</Button></>}>
      <form id="quota-form" onSubmit={submit} noValidate className="stack">
        <p className="muted">{t('Leave a field empty to use the instance default.')}</p>
        {save.isError && <ErrorBanner error={save.error} />}
        {QUOTA_FIELDS.map(({ key, label }) => (
          <Field key={key} label={label} error={bad?.key === key ? t('Use a whole number, or leave it empty.') : null}>
            {({ id, describedBy, invalid }) => <input id={id} name={key} inputMode="numeric" value={values[key] ?? ''} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setValues((v) => ({ ...v, [key]: e.target.value }))} />}
          </Field>
        ))}
      </form>
    </Dialog>
  );
}

function SettingsForm() {
  const t = useT();
  const qc = useQueryClient();
  const q = useQuery({ queryKey: ['admin-settings'], queryFn: ({ signal }) => account.adminSettings(signal), retry: false });
  const [draft, setDraft] = useState<InstanceSettings | null>(null);
  const save = useMutation({ mutationFn: (s: InstanceSettings) => account.adminSetSettings(s), onSuccess: (s) => { qc.setQueryData(['admin-settings'], s); setDraft(null); } });
  if (q.isPending) return <Skeleton lines={2} />;
  if (q.isError) return <ErrorBanner error={q.error} />;
  const cur = draft ?? q.data;
  const num = (v: string) => (/^\d+$/.test(v) ? Number(v) : NaN);
  const valid = [cur.account_cap, ...Object.values(cur.default_quota)].every((n) => Number.isInteger(n) && n >= 0);
  return (
    <form className="stack panel" data-testid="admin-settings" onSubmit={(e) => { e.preventDefault(); if (valid) save.mutate(cur); }} noValidate>
      {save.isError && <ErrorBanner error={save.error} />}
      <Field label={msg('Account cap')} hint={msg('Registration closes while this many accounts exist.')} error={Number.isInteger(cur.account_cap) ? null : t('Use a whole number.')}>
        {({ id, describedBy, invalid }) => <input id={id} name="account_cap" inputMode="numeric" value={Number.isNaN(cur.account_cap) ? '' : String(cur.account_cap)} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setDraft({ ...cur, account_cap: num(e.target.value) })} />}
      </Field>
      {QUOTA_FIELDS.map(({ key, label }) => (
        <Field key={key} label={tx('Default: {what}', { what: tx(label) })} error={Number.isInteger(cur.default_quota[key]) ? null : t('Use a whole number.')}>
          {({ id, describedBy, invalid }) => <input id={id} name={`default-${key}`} inputMode="numeric" value={Number.isNaN(cur.default_quota[key]) ? '' : String(cur.default_quota[key])} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setDraft({ ...cur, default_quota: { ...cur.default_quota, [key]: num(e.target.value) } })} />}
        </Field>
      ))}
      <Button type="submit" busy={save.isPending} disabled={!draft || !valid}>{t('Save settings')}</Button>
    </form>
  );
}

export function AdminUsers() {
  const t = useT();
  const qc = useQueryClient();
  const users = useQuery({ queryKey: ['admin-users'], queryFn: ({ signal }) => account.adminUsers(0, 200, signal), retry: false });
  const audit = useQuery({ queryKey: ['admin-audit'], queryFn: ({ signal }) => account.adminAudit(0, 50, signal), retry: false });
  const update = useMutation({
    mutationFn: ({ uid, body }: { uid: string; body: { state?: 'active' | 'locked'; role?: 'researcher' | 'admin' } }) => account.adminUpdateUser(uid, body),
    onSuccess: () => { void qc.invalidateQueries({ queryKey: ['admin-users'] }); void qc.invalidateQueries({ queryKey: ['admin-audit'] }); },
  });
  const code = useMutation({ mutationFn: (uid: string) => account.adminResetCode(uid) });
  const [quotaFor, setQuotaFor] = useState<AdminUser | null>(null);
  return (
    <div className="stack" data-testid="admin-users">
      <section aria-labelledby="adm-users"><h2 id="adm-users">{t('Accounts')}</h2>
        {update.isError && <ErrorBanner error={update.error} />}
        {code.isError && <ErrorBanner error={code.error} />}
        {code.isSuccess && (
          <Banner tone="warn" live title={tx('One-time reset code')}>
            {t('Give this code to the person by a trusted channel; it is shown only now and expires {when}. They enter it on the reset page as the link token.', { when: fmtDateTime(code.data.expires_at) })}{' '}
            <code data-testid="reset-code">{code.data.token}</code>
          </Banner>
        )}
        {users.isPending ? <Skeleton lines={3} /> : users.isError ? <ErrorBanner error={users.error} /> : (
          <TableScroll label={t('{name}, scrollable', { name: t('Accounts') })}><table className="data"><caption className="visually-hidden">{t('Accounts')}</caption>
            <thead><tr><th scope="col">{t('Name')}</th><th scope="col">{t('State')}</th><th scope="col">{t('Role')}</th><th scope="col" className="num">{t('Projects')}</th><th scope="col" className="num">{t('Jobs today')}</th><th scope="col" className="num">{t('Stored files')}</th><th scope="col">{t('Last seen')}</th><th scope="col"><span className="visually-hidden">{t('Actions')}</span></th></tr></thead>
            <tbody>{users.data.items.map((u) => {
              // A-1 (5 Dec 2026): the same four words on every row said nothing about whose row a button was in. The visible
              // word stays the start of the name (WCAG 2.5.3), the account address follows it.
              const named = (label: string) => t('{action}: {who}', { action: label, who: u.email });
              return (
              <tr key={u.user_id}>
                <th scope="row">{u.display_name}<br /><span className="muted">{u.email}</span></th>
                <td><StatusPill status={u.state === 'active' ? 'completed' : u.state === 'locked' ? 'failed' : 'pending'} label={tx(STATE_LABEL[u.state] ?? u.state)} /></td>
                <td>{t(ROLE_LABEL[u.role] ?? u.role)}</td>
                <td className="num">{u.projects_owned}</td>
                <td className="num">{u.jobs_today}</td>
                <td className="num">{MB(u.storage_bytes)}</td>
                <td>{u.last_seen_at ? fmtDateTime(u.last_seen_at) : '—'}</td>
                <td>
                  <div className="row" style={{ gap: 'var(--space-2)' }}>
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
            );})}</tbody>
          </table></TableScroll>
        )}
      </section>
      {quotaFor && <QuotaDialog user={quotaFor} onClose={() => setQuotaFor(null)} />}
      <section aria-labelledby="adm-settings"><h2 id="adm-settings">{t('Registration and default limits')}</h2><SettingsForm /></section>
      <section aria-labelledby="adm-audit"><h2 id="adm-audit">{t('Audit log')}</h2>
        {audit.isPending ? <Skeleton lines={3} /> : audit.isError ? <ErrorBanner error={audit.error} /> : (
          <TableScroll label={t('{name}, scrollable', { name: t('Audit log') })}><table className="data" data-testid="admin-audit"><caption className="visually-hidden">{t('Audit log')}</caption>
            <thead><tr><th scope="col">{t('When')}</th><th scope="col">{t('Event')}</th><th scope="col">{t('By')}</th><th scope="col">{t('On')}</th></tr></thead>
            <tbody>{audit.data.items.map((e) => (
              <tr key={e.event_id}><td>{fmtDateTime(e.at)}</td><td><code>{e.action}</code></td><td className="mono">{e.actor_id ? e.actor_id.slice(0, 8) : '—'}</td><td className="mono">{e.target_id ? e.target_id.slice(0, 8) : '—'}</td></tr>
            ))}</tbody>
          </table></TableScroll>
        )}
      </section>
    </div>
  );
}
