import { useEffect, useRef, useState, type ReactNode } from 'react';
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom';
import {
  BookOpenText,
  ChevronDown,
  Database,
  FlaskConical,
  FolderKanban,
  Gauge,
  Keyboard,
  LogIn,
  LogOut,
  Menu,
  Moon,
  Presentation,
  SlidersHorizontal,
  Sun,
  UserRound,
  X,
} from 'lucide-react';
import { useMutation } from '@tanstack/react-query';
import { account } from '../api/client';
import { isAccountAdmin, isAccounts, isAdmin, isGuest, rememberLanding, useMe, useResetSession } from '../lib/auth';
import { PRESENTATION_SHORTCUT, usePresentation } from '../lib/presentation';
import { Onboarding } from './Onboarding';
import { ShortcutHelp } from './ShortcutHelp';
import { useTheme } from '../lib/theme';
import { msg, useLang, useT } from '../i18n';

export function BrandMark() {
  return (
    <svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true" className="shell__brand-mark">
      <rect x="2" y="2" width="7" height="7" rx="1.75" fill="var(--accent)" />
      <rect x="11" y="2" width="7" height="7" rx="1.75" stroke="currentColor" strokeWidth="1.5" opacity="0.55" />
      <rect x="2" y="11" width="7" height="7" rx="1.75" stroke="currentColor" strokeWidth="1.5" opacity="0.55" />
      <rect x="11" y="11" width="7" height="7" rx="1.75" fill="var(--accent)" opacity="0.75" />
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
export function LanguageSwitch() {
  const [lang, setLang] = useLang();
  const t = useT();
  const next = lang === 'en' ? 'vi' : 'en';
  const label = lang === 'en' ? t('Switch language to Vietnamese') : t('Switch language to English');
  return (
    <button
      type="button"
      className="shell__pill-btn"
      onClick={() => setLang(next)}
      aria-label={`${lang.toUpperCase()} · ${label}`}   /* WCAG 2.5.3: the visible code ("EN") is part of the name */
      title={label}
      data-testid="language-toggle"
    >
      <span className="shell__lang-code" aria-hidden="true">{lang.toUpperCase()}</span>
    </button>
  );
}

/**
 * Top bar navigation (Option A, reconciled with ui-design §12.1).
 * Workspace items come first, separated from reference/admin pages. In accounts mode (block D), entries a role cannot
 * use are hidden as a convenience only: the API enforces RBAC itself (RBAC-01).
 */
const NAV = [
  { to: '/projects', label: msg('Projects'), icon: FolderKanban, end: false, need: 'user', group: 'workspace' },
  { to: '/', label: msg('New analysis'), icon: FlaskConical, end: true, need: 'user', group: 'workspace' },
  { to: '/model', label: msg('Model & evidence'), icon: BookOpenText, end: false, need: 'any', group: 'reference' },
  { to: '/sources', label: msg('Data & sources'), icon: Database, end: false, need: 'any', group: 'reference' },
  { to: '/admin', label: msg('Admin'), icon: Gauge, end: false, need: 'admin', group: 'reference' },
] as const;

/** Product footer: who and what this is, where the evidence lives, the policies, and the standing limitation of the scores. */
function AppFooter({ guest, accounts }: { guest: boolean; accounts: boolean }) {
  const t = useT();
  return (
    <footer className="shell__footer" aria-label={t('Site information')}>
      <div className="shell__footer-inner">
        <div className="shell__footer-top">
          <div className="shell__footer-brand">
            <Link to={guest ? '/' : '/projects'} className="shell__brand">
              <BrandMark />
              <span>Degron Footprint</span>
            </Link>
            <p>{t('Residue-level degron footprint predictions, built on experimental measurements.')}</p>
          </div>
          {!guest && (
            <nav className="shell__footer-col" aria-labelledby="footer-workspace">
              <h2 id="footer-workspace">{t('Workspace')}</h2>
              <ul>
                <li><Link to="/projects">{t('Projects')}</Link></li>
                <li><Link to="/">{t('New analysis')}</Link></li>
              </ul>
            </nav>
          )}
          <nav className="shell__footer-col" aria-labelledby="footer-evidence">
            <h2 id="footer-evidence">{t('Evidence')}</h2>
            <ul>
              <li><Link to="/model">{t('Model & evidence')}</Link></li>
              <li><Link to="/sources">{t('Data & sources')}</Link></li>
              <li><Link to="/about">{t('About and data')}</Link></li>
            </ul>
          </nav>
          {accounts && (
            <nav className="shell__footer-col" aria-labelledby="footer-legal">
              <h2 id="footer-legal">{t('Legal')}</h2>
              <ul>
                <li><Link to="/privacy">{t('Privacy notice')}</Link></li>
                <li><Link to="/terms">{t('Terms of use')}</Link></li>
              </ul>
            </nav>
          )}
        </div>
        <p className="shell__footer-note" role="note">
          {t('Research prototype. Scores describe one assay (GPS, Zhang et al. 2023) and are not a probability of disease or a diagnosis.')}
        </p>
        <div className="shell__footer-bottom">
          <span>{t('CT553H thesis project · Can Tho University')}</span>
        </div>
      </div>
    </footer>
  );
}

/** Block D: who is signed in, with an account dropdown and separated sign-out; for a guest, sign in and register. */
function UserBlock({
  open,
  onToggle,
  onClose,
  btnRef,
}: {
  open: boolean;
  onToggle: () => void;
  onClose: () => void;
  btnRef: React.RefObject<HTMLButtonElement | null>;
}) {
  const t = useT();
  const me = useMe();
  const navigate = useNavigate();
  const reset = useResetSession();
  const out = useMutation({
    mutationFn: () => account.logout(),
    onSettled: async () => {
      onClose();
      await reset();
      navigate('/', { replace: true });
    },
  });
  if (!isAccounts(me.data)) return null;
  if (isGuest(me.data)) {
    return (
      <div className="shell__guest" data-testid="user-block">
        <Link to="/register" className="shell__guest-link">{t('Register')}</Link>
        <Link to="/sign-in" className="ui-button ui-button--primary shell__signin">
          <LogIn size={16} aria-hidden="true" />
          <span>{t('Sign in')}</span>
        </Link>
      </div>
    );
  }
  const name = me.data?.kind === 'user' ? me.data.me.display_name : '';
  return (
    <div className="shell__dropdown" data-testid="user-block">
      <button
        ref={btnRef}
        type="button"
        className="shell__user-btn"
        aria-expanded={open}
        aria-controls="shell-user-menu"
        onClick={onToggle}
        title={name}
        data-testid="user-menu-button"
      >
        <UserRound size={17} aria-hidden="true" />
        <span className="shell__user-name">{name}</span>
        <ChevronDown size={14} aria-hidden="true" className="shell__chevron" />
      </button>
      <div id="shell-user-menu" className="shell__menu" hidden={!open}>
        <Link to="/account" className="shell__menu-item" onClick={onClose}>
          <UserRound size={17} aria-hidden="true" />
          <span>{t('Your account')}</span>
        </Link>
        {isAccountAdmin(me.data) && (
          <Link to="/admin" className="shell__menu-item" onClick={() => { rememberLanding('console'); onClose(); }} data-testid="admin-console-link">
            <Gauge size={17} aria-hidden="true" />
            <span>{t('Administration')}</span>
          </Link>
        )}
        <hr className="shell__menu-sep" />
        <button
          type="button"
          className="shell__menu-item shell__menu-item--danger"
          onClick={() => out.mutate()}
          aria-busy={out.isPending || undefined}
          data-testid="sign-out"
        >
          <LogOut size={17} aria-hidden="true" />
          <span>{t('Sign out')}</span>
        </button>
      </div>
    </div>
  );
}

export function AppShell({ children }: { children: ReactNode }) {
  const { pathname } = useLocation();
  const main = useRef<HTMLElement>(null);
  const actionsRef = useRef<HTMLDivElement>(null);
  const toolsBtnRef = useRef<HTMLButtonElement>(null);
  const userBtnRef = useRef<HTMLButtonElement>(null);
  const first = useRef(true);
  const [menuOpen, setMenuOpen] = useState(false);
  const [toolsOpen, setToolsOpen] = useState(false);
  const [userOpen, setUserOpen] = useState(false);
  const [shortcutsOpen, setShortcutsOpen] = useState(false);
  const [presenting, togglePresenting] = usePresentation();
  const t = useT();
  const me = useMe();
  const accounts = isAccounts(me.data);
  const guest = isGuest(me.data);
  // The console lives at /admin with its own frame. In the accounts mode it is reached from the account menu and
  // after signing in; the local operator has no account menu, so the link stays in the bar.
  const visible = NAV.filter((n) => n.need === 'any' || (n.need === 'admin' ? isAdmin(me.data) && !accounts : !guest));
  const workspaceNav = visible.filter((n) => n.group === 'workspace');
  const referenceNav = visible.filter((n) => n.group === 'reference');

  // Close menus and move focus to the main region after a route change so keyboard and screen-reader users start there.
  useEffect(() => {
    setMenuOpen(false);
    setToolsOpen(false);
    setUserOpen(false);
    if (first.current) {
      first.current = false;
      return;
    }
    main.current?.focus({ preventScroll: false });
  }, [pathname]);

  // Dismiss open popovers on outside click or Escape, returning focus to the trigger on Escape.
  useEffect(() => {
    if (!toolsOpen && !userOpen) return undefined;
    const onDocDown = (e: MouseEvent) => {
      if (actionsRef.current && !actionsRef.current.contains(e.target as Node)) {
        setToolsOpen(false);
        setUserOpen(false);
      }
    };
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key !== 'Escape') return;
      if (toolsOpen) {
        setToolsOpen(false);
        toolsBtnRef.current?.focus();
      } else if (userOpen) {
        setUserOpen(false);
        userBtnRef.current?.focus();
      }
    };
    document.addEventListener('mousedown', onDocDown);
    document.addEventListener('keydown', onKeyDown);
    return () => {
      document.removeEventListener('mousedown', onDocDown);
      document.removeEventListener('keydown', onKeyDown);
    };
  }, [toolsOpen, userOpen]);

  return (
    <div className="shell">
      <a className="skip-link" href="#main">
        {t('Skip to main content')}
      </a>
      <header className="shell__topbar">
        <div className="shell__bar">
          <Link to={guest ? '/' : '/projects'} className="shell__brand">
            <BrandMark />
            <span>Degron Footprint</span>
          </Link>
          <button
            type="button"
            className="ui-icon-button shell__burger"
            aria-expanded={menuOpen}
            aria-controls="app-nav-panel"
            aria-label={menuOpen ? t('Close menu') : t('Open menu')}
            onClick={() => {
              setMenuOpen((o) => !o);
              setToolsOpen(false);
              setUserOpen(false);
            }}
          >
            {menuOpen ? <X size={22} aria-hidden="true" /> : <Menu size={22} aria-hidden="true" />}
          </button>
          <div id="app-nav-panel" className={`shell__panel${menuOpen ? ' is-open' : ''}`}>
            <nav aria-label={t('Main')} className="shell__nav">
              {workspaceNav.map(({ to, label, icon: Icon, end }) => (
                <NavLink key={to} to={to} end={end}>
                  <Icon size={17} aria-hidden="true" />
                  <span>{t(label)}</span>
                </NavLink>
              ))}
              {workspaceNav.length > 0 && referenceNav.length > 0 && (
                <span className="shell__sep" aria-hidden="true" />
              )}
              {referenceNav.map(({ to, label, icon: Icon, end }) => (
                <NavLink key={to} to={to} end={end}>
                  <Icon size={17} aria-hidden="true" />
                  <span>{t(label)}</span>
                </NavLink>
              ))}
            </nav>
            <div className="shell__actions" ref={actionsRef}>
              <LanguageSwitch />
              <ThemeSwitch />
              <div className="shell__dropdown">
                <button
                  ref={toolsBtnRef}
                  type="button"
                  className="shell__pill-btn"
                  aria-expanded={toolsOpen}
                  aria-controls="shell-tools-menu"
                  aria-label={t('View and shortcuts')}
                  title={t('View and shortcuts')}
                  onClick={() => {
                    setToolsOpen((o) => !o);
                    setUserOpen(false);
                  }}
                  data-testid="tools-menu-button"
                >
                  <SlidersHorizontal size={17} aria-hidden="true" />
                  <ChevronDown size={14} aria-hidden="true" className="shell__chevron" />
                </button>
                <div id="shell-tools-menu" className="shell__menu" hidden={!toolsOpen}>
                  <button
                    type="button"
                    className="shell__menu-item"
                    aria-pressed={presenting}
                    aria-keyshortcuts={PRESENTATION_SHORTCUT}
                    onClick={() => {
                      setToolsOpen(false);
                      setMenuOpen(false);
                      togglePresenting();
                    }}
                    data-testid="presentation-toggle"
                  >
                    <Presentation size={17} aria-hidden="true" />
                    <span>{t('Presentation mode')}</span>
                    <kbd className="shell__kbd" aria-hidden="true">{PRESENTATION_SHORTCUT}</kbd>
                  </button>
                  <button
                    type="button"
                    className="shell__menu-item"
                    aria-keyshortcuts="?"
                    onClick={() => {
                      toolsBtnRef.current?.focus();
                      setToolsOpen(false);
                      setMenuOpen(false);
                      setShortcutsOpen(true);
                    }}
                    data-testid="shortcut-help-button"
                  >
                    <Keyboard size={17} aria-hidden="true" />
                    <span>{t('Keyboard shortcuts')}</span>
                    <kbd className="shell__kbd" aria-hidden="true">?</kbd>
                  </button>
                </div>
              </div>
              <UserBlock
                open={userOpen}
                onToggle={() => {
                  setUserOpen((o) => !o);
                  setToolsOpen(false);
                }}
                onClose={() => setUserOpen(false)}
                btnRef={userBtnRef}
              />
            </div>
          </div>
        </div>
      </header>
      <ShortcutHelp open={shortcutsOpen} onOpenChange={setShortcutsOpen} hideTrigger />
      <div className="shell__main">
        {presenting && (
          <div className="presentation-bar" role="status" data-testid="presentation-bar">
            <span>{t('Presentation mode: larger matrix, secondary tables hidden; warnings and limitations stay.')}</span>
            <button type="button" onClick={togglePresenting} aria-keyshortcuts={PRESENTATION_SHORTCUT}>
              {t('Exit ({key})', { key: PRESENTATION_SHORTCUT })}
            </button>
          </div>
        )}
        <main id="main" ref={main} tabIndex={-1} className="shell__content">
          {!presenting && <Onboarding />}
          {children}
        </main>
        <AppFooter guest={guest} accounts={accounts} />
      </div>
    </div>
  );
}
