import { useRef, useState, type FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { UserPlus } from 'lucide-react';
import { account } from '../api/client';
import { ApiError } from '../api/errors';
import type { Member } from '../api/types';
import { isAccounts, useMe } from '../lib/auth';
import { fmtDateTime } from '../lib/format';
import { msg, tx, useT } from '../i18n';
import { ErrorBanner } from './ErrorBanner';
import { Banner, Button, Field, Select } from './ui';
import { serverText } from '../lib/serverText';

export type ProjectRole = 'owner' | 'editor' | 'viewer' | 'local_operator';

/** The caller's role in a project: always `local_operator` in the local mode (who may do everything there). */
export function useMyRole(pid: string): ProjectRole | undefined {
  const me = useMe();
  const accounts = isAccounts(me.data);
  const q = useQuery({ queryKey: ['members', pid], queryFn: ({ signal }) => account.members(pid, signal), retry: false, enabled: accounts && !!pid });
  if (me.isPending) return undefined;
  if (!accounts) return 'local_operator';
  return q.data?.my_role as ProjectRole | undefined;
}

export const mayWrite = (r: ProjectRole | undefined) => r === 'owner' || r === 'editor' || r === 'local_operator';
export const mayOwn = (r: ProjectRole | undefined) => r === 'owner' || r === 'local_operator';

const ROLE_LABEL: Record<string, string> = { owner: msg('Owner'), editor: msg('Editor'), viewer: msg('Viewer') };

/** UC-18: the owner invites, changes roles and removes; a member sees the list and may leave. Accounts mode only. */
export function MembersPanel({ projectId }: { projectId: string }) {
  const t = useT();
  const qc = useQueryClient();
  const navigate = useNavigate();
  const me = useMe();
  const q = useQuery({ queryKey: ['members', projectId], queryFn: ({ signal }) => account.members(projectId, signal), retry: false });
  const refresh = () => void qc.invalidateQueries({ queryKey: ['members', projectId] });
  const [email, setEmail] = useState('');
  const [role, setRole] = useState<'editor' | 'viewer'>('viewer');
  const [error, setError] = useState<string | null>(null);
  const form = useRef<HTMLFormElement>(null);
  const invite = useMutation({
    mutationFn: () => account.invite(projectId, email.trim(), role),
    onSuccess: () => { setEmail(''); refresh(); },
    onError: (e) => { if (e instanceof ApiError && e.field === 'email') setError(e.message); },
  });
  const change = useMutation({ mutationFn: ({ uid, r }: { uid: string; r: 'editor' | 'viewer' }) => account.changeRole(projectId, uid, r), onSuccess: refresh });
  const remove = useMutation({
    mutationFn: (uid: string) => account.removeMember(projectId, uid),
    onSuccess: (_d, uid) => {
      const self = me.data?.kind === 'user' && me.data.me.user_id === uid;
      if (self) { void qc.invalidateQueries({ queryKey: ['projects'] }); navigate('/projects'); } else refresh();
    },
  });
  if (!isAccounts(me.data)) return null;
  if (q.isPending) return null;
  if (q.isError) return <ErrorBanner error={q.error} />;
  const owner = q.data.my_role === 'owner';
  const myId = me.data?.kind === 'user' ? me.data.me.user_id : null;
  const submit = (ev: FormEvent) => {
    ev.preventDefault();
    if (!/^[^@\s]+@[^@\s]+$/.test(email.trim())) {
      setError(t('Enter an e-mail address.'));
      form.current?.querySelector<HTMLInputElement>('[name="invite-email"]')?.focus();
      return;
    }
    setError(null);
    invite.mutate();
  };
  return (
    <section aria-labelledby="members-h" className="stack" data-testid="members-panel">
      <h2 id="members-h">{t('Members')}</h2>
      <p className="muted">{t('Your role here: {role}. A viewer reads and exports; an editor also saves analyses, runs jobs and imports data; only the owner renames, deletes, shares and exports the project package.', { role: t(ROLE_LABEL[q.data.my_role] ?? q.data.my_role) })}</p>
      {(change.isError || remove.isError) && <ErrorBanner error={change.error ?? remove.error} />}
      <div className="ui-table__scroll">
        <table className="data">
          <caption className="visually-hidden">{t('Members')}</caption>
          <thead><tr><th scope="col">{t('Name')}</th><th scope="col">{t('Role')}</th><th scope="col">{t('State')}</th><th scope="col">{t('Joined')}</th><th scope="col"><span className="visually-hidden">{t('Actions')}</span></th></tr></thead>
          <tbody>
            {q.data.items.map((m: Member) => (
              <tr key={m.user_id}>
                <th scope="row">{m.display_name}{m.email ? <><br /><span className="muted">{m.email}</span></> : null}</th>
                <td>
                  {owner && m.role !== 'owner' ? (
                    <select aria-label={t('Role of {name}', { name: m.display_name })} value={m.role} onChange={(e) => change.mutate({ uid: m.user_id, r: e.target.value as 'editor' | 'viewer' })}>
                      <option value="editor">{t('Editor')}</option>
                      <option value="viewer">{t('Viewer')}</option>
                    </select>
                  ) : t(ROLE_LABEL[m.role] ?? m.role)}
                </td>
                <td>{m.state === 'pending' ? t('Invited, not accepted yet') : t('Active')}</td>
                <td>{m.accepted_at ? fmtDateTime(m.accepted_at) : '—'}</td>
                <td>
                  {m.role !== 'owner' && (owner || m.user_id === myId) && (
                    <Button variant="ghost" onClick={() => remove.mutate(m.user_id)}>
                      {m.user_id === myId ? t('Leave the project') : t('Remove {name}', { name: m.display_name })}
                    </Button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {owner && (
        <form ref={form} onSubmit={submit} noValidate className="stack panel" data-testid="invite-form">
          <h3>{t('Invite someone')}</h3>
          <p className="muted">{t('The person needs an account. They see the invitation on their account page and accept it there; the e-mail they get does not name the project.')}</p>
          {invite.isSuccess && <Banner tone="success" live title={tx('Invitation sent')}>{serverText(invite.data.message)}</Banner>}
          {invite.isError && !error && <ErrorBanner error={invite.error} />}
          <Field label={msg('E-mail address')} required error={error}>
            {({ id, describedBy, invalid }) => <input id={id} name="invite-email" type="email" value={email} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setEmail(e.target.value)} />}
          </Field>
          <Select label={msg('Role')} value={role} onChange={(e) => setRole(e.target.value as 'editor' | 'viewer')}
            options={[{ value: 'viewer', label: msg('Viewer') }, { value: 'editor', label: msg('Editor') }]} />
          <Button type="submit" icon={UserPlus} busy={invite.isPending}>{t('Invite')}</Button>
        </form>
      )}
    </section>
  );
}
