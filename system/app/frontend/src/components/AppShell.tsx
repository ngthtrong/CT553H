import { useEffect, useRef, useState, type ReactNode } from 'react';
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom';
import { BookOpenText, Database, FlaskConical, FolderKanban, Gauge, LogIn, LogOut, Menu, Presentation, UserRound, X } from 'lucide-react';
import { useMutation } from '@tanstack/react-query';
import { account } from '../api/client';
import { isAccounts, isAdmin, isGuest, useMe, useResetSession } from '../lib/auth';
import { PRESENTATION_SHORTCUT, usePresentation } from '../lib/presentation';
import { Onboarding } from './Onboarding';
import { ShortcutHelp } from './ShortcutHelp';
import { useTheme, type ThemeMode } from '../lib/theme';
import { LANGS, msg, useLang, useT, type Lang } from '../i18n';

function ThemeSwitch() {
  const [mode, setMode] = useTheme();
  const t = useT();
  return (
    <label className="row" style={{ gap: '0.4rem' }}>
      <span>{t('Theme')}</span>
      <select value={mode} onChange={(e) => setMode(e.target.value as ThemeMode)} aria-label={t('Colour theme')}>
        <option value="system">{t('System')}</option>
        <option value="light">{t('Light')}</option>
        <option value="dark">{t('Dark')}</option>
      </select>
    </label>
  );
}

/** plan-system 5.3: the interface language; exports and records stay in English. */
function LanguageSwitch() {
  const [lang, setLang] = useLang();
  const t = useT();
  return (
    <label className="row" style={{ gap: '0.4rem' }}>
      <span>{t('Language')}</span>
      <select value={lang} onChange={(e) => setLang(e.target.value as Lang)} aria-label={t('Interface language')} data-testid="language-select">
        {LANGS.map((l) => <option key={l.code} value={l.code} lang={l.code}>{l.label}</option>)}
      </select>
    </label>
  );
}

/**
 * Sidebar navigation of ui-design §12.1. In the local mode there is no account menu. In the accounts mode (block D)
 * entries a role cannot use are hidden — a convenience only: the API refuses them itself (RBAC-01).
 */
const NAV = [
  { to: '/projects', label: msg('Projects'), icon: FolderKanban, end: false, need: 'user' },
  { to: '/', label: msg('New analysis'), icon: FlaskConical, end: true, need: 'user' },
  { to: '/model', label: msg('Model & evidence'), icon: BookOpenText, end: false, need: 'any' },
  { to: '/sources', label: msg('Data & sources'), icon: Database, end: false, need: 'any' },
  { to: '/admin', label: msg('Admin'), icon: Gauge, end: false, need: 'admin' },
] as const;

/** Block D: who is signed in, with the account page and sign-out; for a guest, sign in and register. */
function UserBlock() {
  const t = useT();
  const me = useMe();
  const navigate = useNavigate();
  const reset = useResetSession();
  const out = useMutation({ mutationFn: () => account.logout(), onSettled: async () => { await reset(); navigate('/', { replace: true }); } });
  if (!isAccounts(me.data)) return null;
  if (isGuest(me.data)) {
    return (
      <div className="stack shell__user" data-testid="user-block">
        <Link to="/sign-in" className="ui-button ui-button--primary"><LogIn size={18} aria-hidden="true" /> {t('Sign in')}</Link>
        <Link to="/register">{t('Register')}</Link>
      </div>
    );
  }
  const name = me.data?.kind === 'user' ? me.data.me.display_name : '';
  return (
    <div className="stack shell__user" data-testid="user-block">
      <span>{t('Signed in as {name}', { name })}</span>
      <Link to="/account"><UserRound size={18} aria-hidden="true" /> {t('Your account')}</Link>
      <button type="button" className="ui-button ui-button--secondary" onClick={() => out.mutate()} aria-busy={out.isPending || undefined} data-testid="sign-out">
        <LogOut size={18} aria-hidden="true" /> {t('Sign out')}
      </button>
    </div>
  );
}

export function AppShell({ children }: { children: ReactNode }) {
  const { pathname } = useLocation();
  const main = useRef<HTMLElement>(null);
  const first = useRef(true);
  const [menuOpen, setMenuOpen] = useState(false);
  const [presenting, togglePresenting] = usePresentation();
  const t = useT();
  const me = useMe();
  const accounts = isAccounts(me.data);
  const visible = NAV.filter((n) => n.need === 'any' || (n.need === 'admin' ? isAdmin(me.data) : !isGuest(me.data)));

  // After a route change, move focus to the main region so keyboard and screen-reader users start at the new page.
  useEffect(() => {
    setMenuOpen(false);
    if (first.current) {
      first.current = false;
      return;
    }
    main.current?.focus({ preventScroll: false });
  }, [pathname]);

  return (
    <div className="shell">
      <a className="skip-link" href="#main">
        {t('Skip to main content')}
      </a>
      <aside id="app-sidebar" className={`shell__sidebar${menuOpen ? ' is-open' : ''}`} aria-label={t('Workspace')}>
        <Link to="/projects" className="shell__brand">
          <span>
            Degron Footprint
            <small>{accounts ? t('Demo instance') : t('Local workspace')}</small>
          </span>
        </Link>
        <nav aria-label={t('Main')} className="shell__nav">
          {visible.map(({ to, label, icon: Icon, end }) => (
            <NavLink key={to} to={to} end={end}>
              <Icon size={20} aria-hidden="true" />
              {t(label)}
            </NavLink>
          ))}
        </nav>
        <div className="shell__foot">
          <UserBlock />
          <button type="button" className="ui-button" aria-pressed={presenting} onClick={togglePresenting} aria-keyshortcuts={PRESENTATION_SHORTCUT} data-testid="presentation-toggle">
            <Presentation size={18} aria-hidden="true" /> {t('Presentation mode')}
          </button>
          <ShortcutHelp />
          <ThemeSwitch />
          <LanguageSwitch />
          {accounts
            ? <span>{t('Demo instance: what you save is kept on this server.')}{' '}<Link to="/privacy">{t('Privacy notice')}</Link></span>
            : <span>{t('Runs on this computer; nothing is sent elsewhere.')}</span>}
        </div>
      </aside>
      <div className="shell__main">
        <header className="shell__topbar">
          <Link to="/projects" className="shell__brand">
            Degron Footprint
          </Link>
          <button
            type="button"
            className="ui-icon-button"
            aria-expanded={menuOpen}
            aria-controls="app-sidebar"
            aria-label={menuOpen ? t('Close menu') : t('Open menu')}
            onClick={() => setMenuOpen((o) => !o)}
          >
            {menuOpen ? <X size={22} aria-hidden="true" /> : <Menu size={22} aria-hidden="true" />}
          </button>
        </header>
        {presenting && (
          <div className="presentation-bar" role="status" data-testid="presentation-bar">
            <span>{t('Presentation mode: larger matrix, secondary tables hidden; warnings and limitations stay.')}</span>
            <button type="button" onClick={togglePresenting} aria-keyshortcuts={PRESENTATION_SHORTCUT}>{t('Exit ({key})', { key: PRESENTATION_SHORTCUT })}</button>
          </div>
        )}
        <main id="main" ref={main} tabIndex={-1} className="shell__content">
          {!presenting && <Onboarding />}
          {children}
        </main>
        <footer className="shell__footer">
          {t('Research prototype. Scores describe one assay (GPS, Zhang et al. 2023) and are not a probability of disease or a diagnosis.')}
        </footer>
      </div>
    </div>
  );
}
