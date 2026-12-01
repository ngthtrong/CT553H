import type { ReactNode } from 'react';
import { Link, Navigate, useLocation } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { LogIn, UserPlus } from 'lucide-react';
import { account } from '../api/client';
import { guestMayOpen, useMe } from '../lib/auth';
import { useDocumentTitle } from '../lib/hooks';
import { msg, useT } from '../i18n';
import { Banner, Skeleton } from './ui';

/**
 * Block D, FR-89: in the accounts mode a guest who opens a page that needs an account is sent to sign in, with the
 * page to come back to (an internal path only, checked again on the way back by `safeReturnPath`). This is a
 * convenience on top of the API, which refuses the same requests itself (RBAC-01); in the local mode it does nothing.
 */
export function AuthGate({ children }: { children: ReactNode }) {
  const me = useMe();
  const { pathname, search } = useLocation();
  // While the answer is pending the page renders as before, so the local mode draws exactly as it did; the API
  // refuses a guest's requests by itself, and the redirect follows as soon as the answer says "guest".
  if (me.data?.kind === 'guest' && !guestMayOpen(pathname)) {
    return <Navigate to={`/sign-in?next=${encodeURIComponent(pathname + search)}`} replace />;
  }
  return <>{children}</>;
}

/** UC-19: what a guest sees first — a short introduction, the sample tiles, the model card and how to sign in. */
export function GuestHome() {
  useDocumentTitle(msg('Degron Footprint demo'));
  const t = useT();
  const demo = useQuery({ queryKey: ['demo'], queryFn: ({ signal }) => account.demo(signal), retry: false });
  return (
    <div className="stack" data-testid="guest-home">
      <h1>{t('Degron Footprint demo')}</h1>
      <Banner tone="info" title={t('Research prototype')}>
        {t('Scores describe one assay (GPS, Zhang et al. 2023), come from a development-stage model and are not a probability of disease or a diagnosis.')}
      </Banner>
      <p>{t('Without an account you can score a few sample tiles and read the model card and the data sources. Nothing you do as a guest is stored.')}</p>
      <section aria-labelledby="guest-tiles">
        <h2 id="guest-tiles">{t('Sample tiles')}</h2>
        {demo.isPending && <Skeleton lines={2} />}
        {demo.data && demo.data.tiles.length === 0 && <p className="muted">{t('This instance offers no sample tile; sign in to score tiles.')}</p>}
        {demo.data && demo.data.tiles.length > 0 && (
          <ul data-testid="sample-tiles">
            {demo.data.tiles.map((d) => (
              <li key={`${d.uniprot_id}-${d.tile_index}`}>
                <Link to={`/result/uniprot/${encodeURIComponent(d.uniprot_id)}/${d.tile_index}`}>
                  {t('{acc}, tile {n}', { acc: d.uniprot_id, n: d.tile_index })}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
      <div className="row">
        <Link className="ui-button ui-button--primary" to="/sign-in"><LogIn size={18} aria-hidden="true" /> {t('Sign in')}</Link>
        <Link className="ui-button ui-button--secondary" to="/register"><UserPlus size={18} aria-hidden="true" /> {t('Register')}</Link>
        <Link to="/model">{t('Model & evidence')}</Link>
        <Link to="/sources">{t('Data & sources')}</Link>
      </div>
    </div>
  );
}
