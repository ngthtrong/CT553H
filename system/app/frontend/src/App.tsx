import { lazy, Suspense } from 'react';
import { Navigate, Route, Routes, useLocation } from 'react-router-dom';
import { AppShell } from './components/AppShell';
import { AuthGate, GuestHome } from './components/AuthGate';
import { isGuest, useMe } from './lib/auth';
import { AccountPage, ForgotPasswordPage, RegisterPage, ResetPasswordPage, SignInPage, VerifyPage } from './pages/AccountPages';
import { PrivacyPage, TermsPage } from './pages/PolicyPages';
import { useLang } from './i18n';
import { AboutPage } from './pages/AboutPage';
import { AnalysisPage } from './pages/AnalysisPage';
import { DatasetPage, ImportPage } from './pages/ImportPages';
import { JobPage } from './pages/JobPage';
import { ProjectPage } from './pages/ProjectPage';
import { ProjectsPage } from './pages/ProjectsPage';
import { InputPage } from './pages/InputPage';
import { ModelCardPage } from './pages/ModelCardPage';
import { ModelComparisonPage } from './pages/ModelComparisonPage';
import { NotFoundPage } from './pages/NotFoundPage';
import { StoredResultPage, TypedResultPage } from './pages/ResultPage';
import { SharedPage } from './pages/SharedPage';
import { TilePickerPage } from './pages/TilePickerPage';

// Development-only review page (WP1.8); the import is dropped from production builds.
// The administration console is its own chunk: its code and styles are fetched only when someone opens /admin.
const AdminApp = lazy(() => import('./admin/AdminApp'));

const StyleguidePage = import.meta.env.DEV ? lazy(() => import('./pages/StyleguidePage').then((m) => ({ default: m.StyleguidePage }))) : null;

/** "/" is the analysis input; for a guest of the accounts mode it is the demo page (UC-19). */
function Home() {
  const me = useMe();
  return isGuest(me.data) ? <GuestHome /> : <InputPage />;
}

export function App() {
  // plan-system 5.3: the whole tree renders again when the language changes, so texts translated with `tx()`
  // during render (outside a hook) follow the choice too.
  useLang();
  const { pathname } = useLocation();
  if (pathname === '/admin' || pathname.startsWith('/admin/')) {
    return <Suspense fallback={null}><AdminApp /></Suspense>;
  }
  return (
    <AppShell>
      <AuthGate>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/new" element={<InputPage />} />
        <Route path="/projects" element={<ProjectsPage />} />
        <Route path="/projects/:id" element={<ProjectPage />} />
        <Route path="/analyses/:id" element={<AnalysisPage />} />
        <Route path="/jobs/:id" element={<JobPage />} />
        <Route path="/import" element={<ImportPage />} />
        <Route path="/datasets/:id" element={<DatasetPage />} />
        <Route path="/model-comparisons/:id" element={<ModelComparisonPage />} />
        <Route path="/protein/:acc" element={<TilePickerPage />} />
        <Route path="/result" element={<TypedResultPage />} />
        <Route path="/result/uniprot/:acc/:n" element={<StoredResultPage />} />
        <Route path="/shared/:runId" element={<SharedPage />} />
        <Route path="/model" element={<ModelCardPage />} />
        <Route path="/model/:id" element={<ModelCardPage />} />
        <Route path="/about" element={<AboutPage />} />
        <Route path="/sources" element={<AboutPage />} />
        <Route path="/sign-in" element={<SignInPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/verify" element={<VerifyPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/reset-password" element={<ResetPasswordPage />} />
        <Route path="/account" element={<AccountPage />} />
        <Route path="/privacy" element={<PrivacyPage />} />
        <Route path="/terms" element={<TermsPage />} />
        {StyleguidePage && (
          <Route path="/__styleguide" element={<Suspense fallback={null}><StyleguidePage /></Suspense>} />
        )}
        <Route path="/index.html" element={<Navigate to="/" replace />} />
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
      </AuthGate>
    </AppShell>
  );
}
