import { Navigate, Route, Routes, useLocation } from 'react-router-dom';
import { Link } from 'react-router-dom';
import { Skeleton } from '../components/ui';
import { isAdmin, useMe } from '../lib/auth';
import { useDocumentTitle } from '../lib/hooks';
import { msg, useT } from '../i18n';
import { AdminShell } from './AdminShell';
import { AccountsPage } from './pages/AccountsPage';
import { AuditPage } from './pages/AuditPage';
import { JobsPage } from './pages/JobsPage';
import { LimitsPage } from './pages/LimitsPage';
import { ModelsPage } from './pages/ModelsPage';
import { OverviewPage } from './pages/OverviewPage';
import { SessionsPage } from './pages/SessionsPage';
import { UsagePage } from './pages/UsagePage';

function Forbidden() {
  useDocumentTitle(msg('Not allowed'));
  const t = useT();
  return (
    <main className="shell__content" id="main" tabIndex={-1}>
      <h1>{t('Not allowed')}</h1>
      <p>{t('This area is for administrators.')}</p>
      <p><Link to="/">{t('Back to the workspace')}</Link></p>
    </main>
  );
}

/** The console's routes behind the role check. The check is a convenience: every /v1/admin route refuses a non-administrator itself. */
export default function AdminApp() {
  const me = useMe();
  const { pathname, search } = useLocation();
  if (me.isPending) return <main className="shell__content"><Skeleton lines={3} /></main>;
  if (me.data?.kind === 'guest') return <Navigate to={`/sign-in?next=${encodeURIComponent(pathname + search)}`} replace />;
  if (!isAdmin(me.data)) return <Forbidden />;
  return (
    <Routes>
      <Route path="/admin" element={<AdminShell />}>
        <Route index element={<OverviewPage />} />
        <Route path="accounts" element={<AccountsPage />} />
        <Route path="sessions" element={<SessionsPage />} />
        <Route path="limits" element={<LimitsPage />} />
        <Route path="usage" element={<UsagePage />} />
        <Route path="models" element={<ModelsPage />} />
        <Route path="jobs" element={<JobsPage />} />
        <Route path="audit" element={<AuditPage />} />
        <Route path="*" element={<Navigate to="/admin" replace />} />
      </Route>
    </Routes>
  );
}
