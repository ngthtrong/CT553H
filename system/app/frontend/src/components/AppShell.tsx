import { useEffect, useRef, useState, type ReactNode } from 'react';
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom';
import { BookOpenText, Database, FlaskConical, FolderKanban, Gauge, LogIn, LogOut, Menu, Moon, PanelLeftClose, PanelLeftOpen, Presentation, Sun, UserRound, X } from 'lucide-react';
import { useMutation } from '@tanstack/react-query';
import { account } from '../api/client';
import { isAccounts, isAdmin, isGuest, useMe, useResetSession } from '../lib/auth';
import { PRESENTATION_SHORTCUT, usePresentation } from '../lib/presentation';
import { Onboarding } from './Onboarding';
import { ShortcutHelp } from './ShortcutHelp';
import { useTheme } from '../lib/theme';
import { msg, useLang, useT } from '../i18n';

const SIDEBAR_KEY = 'df-sidebar-hidden';

function readSidebarHidden(): boolean {
  try {
    return window.localStorage.getItem(SIDEBAR_KEY) === '1';
  } catch {
    return false;
  }
}

function FlagIcon({ lang }: { lang: 'en' | 'vi' }) {
  if (lang === 'vi') {
    return (
      <svg width="20" height="14" viewBox="0 0 20 14" aria-hidden="true" style={{ borderRadius: 2, display: 'block' }}>
        <rect width="20" height="14" fill="#da251d" />
        <polygon points="10,2.6 11.1,6 14.7,6 11.8,8.1 12.9,11.5 10,9.4 7.1,11.5 8.2,8.1 5.3,6 8.9,6" fill="#ff0" />
      </svg>
    );
  }
  return (
    <svg width="20" height="14" viewBox="0 0 20 14" aria-hidden="true" style={{ borderRadius: 2, display: 'block' }}>
      <rect width="20" height="14" fill="#012169" />
      <path d="M0,0 L20,14 M20,0 L0,14" stroke="#fff" strokeWidth="2.4" />
      <path d="M0,0 L20,14 M20,0 L0,14" stroke="#c8102e" strokeWidth="1.2" />
      <path d="M10,0 V14 M0,7 H20" stroke="#fff" strokeWidth="4" />
      <path d="M10,0 V14 M0,7 H20" stroke="#c8102e" strokeWidth="2.4" />
    </svg>
  );
}

function ThemeSwitch() {
  const [mode, setMode] = useTheme();
  const t = useT();
  const next = mode === 'light' ? 'dark' : 'light';
  const label = mode === 'light' ? t('Switch to dark theme') : t('Switch to light theme');
  return (
    <button
      type="button"
      className="ui-icon-button"
      onClick={() => setMode(next)}
      aria-label={label}
      title={label}
      data-testid="theme-toggle"
    >
      {mode === 'dark' ? <Moon size={18} aria-hidden="true" /> : <Sun size={18} aria-hidden="true" />}
    </button>
  );
}

/** plan-system 5.3: the interface language; exports and records stay in English. */
function LanguageSwitch() {
  const [lang, setLang] = useLang();
  const t = useT();
  const next = lang === 'en' ? 'vi' : 'en';
  const label = lang === 'en' ? t('Switch language to Vietnamese') : t('Switch language to English');
  return (
    <button
      type="button"
      className="ui-icon-button"
      onClick={() => setLang(next)}
      aria-label={label}
      title={label}
      data-testid="language-toggle"
    >
      <FlagIcon lang={lang} />
    </button>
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
    <div className="shell__user shell__user--signed" data-testid="user-block">
      <Link to="/account" className="shell__account" title={name}>
        <UserRound size={18} aria-hidden="true" />
        <span>{name}</span>
      </Link>
      <button
        type="button"
        className="ui-icon-button"
        onClick={() => out.mutate()}
        aria-busy={out.isPending || undefined}
        aria-label={t('Sign out')}
        title={t('Sign out')}
        data-testid="sign-out"
      >
        <LogOut size={18} aria-hidden="true" />
      </button>
    </div>
  );
}

export function AppShell({ children }: { children: ReactNode }) {
  const { pathname } = useLocation();
  const main = useRef<HTMLElement>(null);
  const first = useRef(true);
  const [menuOpen, setMenuOpen] = useState(false);
  const [sidebarHidden, setSidebarHiddenState] = useState(readSidebarHidden);
  const [presenting, togglePresenting] = usePresentation();
  const t = useT();
  const me = useMe();
  const accounts = isAccounts(me.data);
  const visible = NAV.filter((n) => n.need === 'any' || (n.need === 'admin' ? isAdmin(me.data) : !isGuest(me.data)));

  const setSidebarHidden = (hidden: boolean) => {
    setSidebarHiddenState(hidden);
    try {
      if (hidden) window.localStorage.setItem(SIDEBAR_KEY, '1');
      else window.localStorage.removeItem(SIDEBAR_KEY);
    } catch {
      // Storage may be blocked; the choice then lasts for this page view only.
    }
  };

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
    <div className={`shell${sidebarHidden && !presenting ? ' shell--collapsed' : ''}`}>
      <a className="skip-link" href="#main">
        {t('Skip to main content')}
      </a>
      <aside id="app-sidebar" className={`shell__sidebar${menuOpen ? ' is-open' : ''}`} aria-label={t('Workspace')}>
        <div className="shell__head">
          <Link to="/projects" className="shell__brand">
            Degron Footprint
          </Link>
          <button
            type="button"
            className="ui-icon-button shell__collapse"
            aria-expanded={!sidebarHidden}
            aria-controls="app-sidebar"
            aria-label={t('Hide sidebar')}
            title={t('Hide sidebar')}
            data-testid="sidebar-collapse"
            onClick={() => setSidebarHidden(true)}
          >
            <PanelLeftClose size={18} aria-hidden="true" />
          </button>
        </div>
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
          <div className="shell__tools">
            <ThemeSwitch />
            <LanguageSwitch />
            <button
              type="button"
              className="ui-icon-button"
              aria-pressed={presenting}
              aria-label={t('Presentation mode')}
              title={t('Presentation mode')}
              onClick={togglePresenting}
              aria-keyshortcuts={PRESENTATION_SHORTCUT}
              data-testid="presentation-toggle"
            >
              <Presentation size={18} aria-hidden="true" />
            </button>
            <ShortcutHelp />
          </div>
        </div>
      </aside>
      <div className="shell__main">
        {sidebarHidden && !presenting && (
          <button
            type="button"
            className="ui-icon-button shell__reopen"
            aria-expanded={false}
            aria-controls="app-sidebar"
            aria-label={t('Show sidebar')}
            title={t('Show sidebar')}
            data-testid="sidebar-expand"
            onClick={() => setSidebarHidden(false)}
          >
            <PanelLeftOpen size={18} aria-hidden="true" />
          </button>
        )}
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
          {accounts && <> · <Link to="/privacy">{t('Privacy notice')}</Link></>}
        </footer>
      </div>
    </div>
  );
}
