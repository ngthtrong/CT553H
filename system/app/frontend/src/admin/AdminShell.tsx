import { useEffect, useRef, useState } from 'react';
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { useMutation } from '@tanstack/react-query';
import { Activity, Cpu, KeyRound, LayoutDashboard, ListChecks, LogOut, Menu, ScrollText, SlidersHorizontal, Users, X, ArrowUpRight, type LucideIcon } from 'lucide-react';
import { account } from '../api/client';
import { BrandMark, LanguageSwitch } from '../components/AppShell';
import { isAccounts, rememberLanding, useMe, useResetSession } from '../lib/auth';
import { msg, useT } from '../i18n';
import '../styles/admin.css';

/**
 * The administration console (plan-admin-console-2026-12-06): its own frame and dark palette, apart from the researcher's
 * workspace. Counts and states only; no link leads to a project's contents (NFR-09). The API checks the role itself;
 * the public entry point refuses /v1/admin* altogether, so the console is reached through the server's loopback.
 */
type Item = { to: string; label: string; icon: LucideIcon; end?: boolean; accounts?: boolean };
const GROUPS: { label: string; items: Item[] }[] = [
  {
    label: msg('Operate'),
    items: [
      { to: '/admin', label: msg('Overview'), icon: LayoutDashboard, end: true },
      { to: '/admin/accounts', label: msg('Accounts'), icon: Users, accounts: true },
      { to: '/admin/sessions', label: msg('Sessions'), icon: KeyRound, accounts: true },
      { to: '/admin/limits', label: msg('Limits'), icon: SlidersHorizontal, accounts: true },
    ],
  },
  {
    label: msg('Monitor'),
    items: [
      { to: '/admin/usage', label: msg('Usage'), icon: Activity, accounts: true },
      { to: '/admin/models', label: msg('Models'), icon: Cpu },
      { to: '/admin/jobs', label: msg('Jobs & workers'), icon: ListChecks },
      { to: '/admin/audit', label: msg('Audit log'), icon: ScrollText, accounts: true },
    ],
  },
];

export function AdminShell() {
  const t = useT();
  const me = useMe();
  const accounts = isAccounts(me.data);
  const { pathname } = useLocation();
  const navigate = useNavigate();
  const reset = useResetSession();
  const main = useRef<HTMLElement>(null);
  const first = useRef(true);
  const [open, setOpen] = useState(false);
  const name = me.data?.kind === 'user' ? me.data.me.display_name : t('Local operator');
  const out = useMutation({
    mutationFn: () => account.logout(),
    onSettled: async () => { await reset(); navigate('/', { replace: true }); },
  });

  // The page behind the console is dark too, so an overscroll or a short page never shows the light workspace.
  useEffect(() => {
    document.documentElement.classList.add('admin-active');
    return () => document.documentElement.classList.remove('admin-active');
  }, []);
  // A route change closes the drawer and moves focus to the new page, as the workspace shell does.
  useEffect(() => {
    setOpen(false);
    if (first.current) { first.current = false; return; }
    main.current?.focus();
  }, [pathname]);

  return (
    <div className="admin-root" data-testid="admin-console">
      <a className="skip-link" href="#admin-main">{t('Skip to main content')}</a>
      <header className="admin-topbar">
        <Link to="/admin" className="admin-brand"><BrandMark /><span>{t('Degron Footprint')}</span><b>{t('Administration')}</b></Link>
        <button
          type="button"
          className="ui-icon-button admin-burger"
          aria-expanded={open}
          aria-controls="admin-rail"
          aria-label={open ? t('Close menu') : t('Open menu')}
          onClick={() => setOpen((o) => !o)}
        >
          {open ? <X size={22} aria-hidden="true" /> : <Menu size={22} aria-hidden="true" />}
        </button>
      </header>
      <aside id="admin-rail" className={`admin-rail${open ? ' is-open' : ''}`}>
        <Link to="/admin" className="admin-brand admin-brand--rail"><BrandMark /><span>{t('Degron Footprint')}</span><b>{t('Administration')}</b></Link>
        <nav aria-label={t('Administration')} className="admin-nav">
          {GROUPS.map((g) => {
            const items = g.items.filter((i) => !i.accounts || accounts);
            if (items.length === 0) return null;
            return (
              <div key={g.label} className="admin-nav__group">
                <p className="admin-nav__label" id={`admin-grp-${g.label}`}>{t(g.label)}</p>
                <ul aria-labelledby={`admin-grp-${g.label}`}>
                  {items.map(({ to, label, icon: Icon, end }) => (
                    <li key={to}>
                      <NavLink to={to} end={end}><Icon size={18} aria-hidden="true" /><span>{t(label)}</span></NavLink>
                    </li>
                  ))}
                </ul>
              </div>
            );
          })}
        </nav>
        <div className="admin-rail__foot">
          <Link to="/projects" className="admin-rail__switch" onClick={() => rememberLanding('workspace')}>
            <ArrowUpRight size={18} aria-hidden="true" /><span>{t('Open workspace')}</span>
          </Link>
          <div className="admin-rail__who">
            <span className="admin-rail__name" title={name}>{name}</span>
            <LanguageSwitch />
            {accounts && (
              <button type="button" className="ui-icon-button" onClick={() => out.mutate()} aria-busy={out.isPending || undefined}
                aria-label={t('Sign out')} title={t('Sign out')} data-testid="admin-sign-out">
                <LogOut size={18} aria-hidden="true" />
              </button>
            )}
          </div>
        </div>
      </aside>
      <main id="admin-main" ref={main} tabIndex={-1} className="admin-main"><Outlet /></main>
    </div>
  );
}
