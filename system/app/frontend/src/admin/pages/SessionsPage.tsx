import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { account } from '../../api/client';
import type { AdminSessionPage } from '../../api/types';
import { ErrorBanner } from '../../components/ErrorBanner';
import { Banner, Button, Dialog, TableScroll } from '../../components/ui';
import { fmtDateTime } from '../../lib/format';
import { useDocumentTitle } from '../../lib/hooks';
import { msg, useT } from '../../i18n';
import { Async, PageHead, ServerPager } from '../common';

type Row = AdminSessionPage['items'][number];
const PAGE = 25;

/** D3-C: who is signed in, as a count per account. A token, an address or a browser string is never stored or shown. */
export function SessionsPage() {
  useDocumentTitle(msg('Sessions'));
  const t = useT();
  const qc = useQueryClient();
  const [offset, setOffset] = useState(0);
  const [target, setTarget] = useState<Row | null>(null);
  const q = useQuery({ queryKey: ['admin-sessions', offset], queryFn: ({ signal }) => account.adminSessions(offset, PAGE, signal), retry: false, refetchInterval: 30_000, placeholderData: (p) => p });
  const revoke = useMutation({
    mutationFn: (uid: string) => account.adminRevokeSessions(uid),
    onSuccess: () => { setTarget(null); void qc.invalidateQueries({ queryKey: ['admin-sessions'] }); void qc.invalidateQueries({ queryKey: ['admin-audit'] }); },
  });
  return (
    <div className="stack">
      <PageHead title={t('Sessions')} lead={t('Accounts that are signed in now, and how many times. Signing someone out ends every session they hold and is written to the audit log.')} />
      {revoke.isSuccess && <Banner tone="success" live title={t('Signed out')}>{t('{n} sessions ended.', { n: revoke.data.revoked })}</Banner>}
      {revoke.isError && <ErrorBanner error={revoke.error} />}
      <Async q={q} lines={3}>
        {(d) => (
          <>
            <p className="muted" data-testid="admin-sessions-total">{t('{n} live sessions across {m} accounts.', { n: d.sessions_total, m: d.total })}</p>
            <TableScroll label={t('{name}, scrollable', { name: t('Sessions') })}>
              <table className="data" data-testid="admin-sessions"><caption className="visually-hidden">{t('Sessions')}</caption>
                <thead><tr><th scope="col">{t('Name')}</th><th scope="col" className="num">{t('Sessions')}</th><th scope="col">{t('First signed in')}</th><th scope="col">{t('Last seen')}</th><th scope="col"><span className="visually-hidden">{t('Actions')}</span></th></tr></thead>
                <tbody>
                  {d.items.map((r) => (
                    <tr key={r.user_id}>
                      <th scope="row">{r.display_name}<br /><span className="muted">{r.email}</span></th>
                      <td className="num">{r.sessions}</td>
                      <td>{fmtDateTime(r.oldest_created_at)}</td>
                      <td>{fmtDateTime(r.last_seen_at)}</td>
                      <td><Button variant="ghost" aria-label={t('{action}: {who}', { action: t('Sign out everywhere'), who: r.email })} onClick={() => setTarget(r)}>{t('Sign out everywhere')}</Button></td>
                    </tr>
                  ))}
                  {d.items.length === 0 && <tr><td colSpan={5} className="muted">{t('Nobody is signed in.')}</td></tr>}
                </tbody>
              </table>
            </TableScroll>
            <ServerPager offset={d.offset} limit={PAGE} total={d.total} onOffset={setOffset} caption={t('Sessions')} />
          </>
        )}
      </Async>
      {target && (
        <Dialog open title={t('Sign out {name} everywhere?', { name: target.display_name })} onClose={() => setTarget(null)}
          actions={<><Button variant="danger" busy={revoke.isPending} onClick={() => revoke.mutate(target.user_id)}>{t('Sign out everywhere')}</Button><Button onClick={() => setTarget(null)}>{t('Cancel')}</Button></>}>
          <p>{t('Every browser of this account is signed out at once. Unsaved work in an open page is lost, saved projects are not touched.')}</p>
        </Dialog>
      )}
    </div>
  );
}
