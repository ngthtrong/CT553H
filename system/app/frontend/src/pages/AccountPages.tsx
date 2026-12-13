import { useEffect, useRef, useState, type FormEvent, type ReactNode } from 'react';
import { Link, Navigate, useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { KeyRound, LogIn, Trash2, UserPlus } from 'lucide-react';
import { account } from '../api/client';
import { ApiError } from '../api/errors';
import { ErrorBanner } from '../components/ErrorBanner';
import { Banner, Button, Field, Skeleton } from '../components/ui';
import { homeForRole, rememberLanding, safeReturnPath, tokenFromHash, useMe, useResetSession } from '../lib/auth';
import { fmtDateTime } from '../lib/format';
import { useDocumentTitle } from '../lib/hooks';
import { msg, tx, useT } from '../i18n';
import { serverText } from '../lib/serverText';

/**
 * Account screens of block D (UC-14, UC-15, FR-89). Used only when the server runs with DF_AUTH_MODE=accounts; in the
 * local mode they send the reader home. Errors appear beside the field they concern (`aria-describedby` through
 * `Field`), and focus moves to the first field in error so a keyboard or screen-reader user lands on it.
 */

const MIN_PASSWORD = 12;
const ROLE_NAME: Record<string, string> = { admin: msg('Administrator'), researcher: msg('Researcher'), editor: msg('Editor'), viewer: msg('Viewer') };

type Errors = Record<string, string | null>;

/** The server's answer to a form, split into a field error (when it names a field) and a page-level error. */
function split(e: unknown, fields: string[]): { field: Errors; page: unknown } {
  if (e instanceof ApiError && e.field && fields.includes(e.field)) return { field: { [e.field]: e.message }, page: null };
  return { field: {}, page: e };
}

function useFocusFirstError(errors: Errors, form: React.RefObject<HTMLFormElement | null>) {
  useEffect(() => {
    const first = Object.entries(errors).find(([, v]) => v)?.[0];
    if (!first || !form.current) return;
    form.current.querySelector<HTMLElement>(`[name="${first}"]`)?.focus();
  }, [errors, form]);
}

function AccountsOnly({ children }: { children: ReactNode }) {
  const me = useMe();
  if (me.isPending) return <Skeleton lines={3} />;
  if (me.data?.kind === 'local') return <Navigate to="/" replace />;
  return <>{children}</>;
}

function Card({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="stack auth-card">
      <h1>{tx(title)}</h1>
      {children}
    </div>
  );
}

// --- sign in ----------------------------------------------------------------------------------------------------

export function SignInPage() {
  useDocumentTitle(msg('Sign in'));
  const t = useT();
  const [params] = useSearchParams();
  const next = safeReturnPath(params.get('next'));
  const navigate = useNavigate();
  const reset = useResetSession();
  const form = useRef<HTMLFormElement>(null);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errors, setErrors] = useState<Errors>({});
  useFocusFirstError(errors, form);
  const login = useMutation({
    mutationFn: () => account.login(email.trim(), password),
    onSuccess: async (me) => {
      rememberLanding('console');          // a new session starts on the console again (plan-admin-console D2-A)
      await reset();
      // A return path the person came with wins; otherwise an administrator lands on the console.
      navigate(params.get('next') && next !== '/' ? next : homeForRole(me.mode, me.role), { replace: true });
    },
    onError: (e) => { setPassword(''); setErrors(split(e, ['email', 'password']).field); },
  });
  const submit = (ev: FormEvent) => {
    ev.preventDefault();
    const errs: Errors = {
      email: email.trim() ? null : t('Enter your e-mail address.'),
      password: password ? null : t('Enter your password.'),
    };
    setErrors(errs);
    if (!errs.email && !errs.password) login.mutate();
  };
  const pageError = login.isError && !split(login.error, ['email', 'password']).field.email ? login.error : null;
  return (
    <AccountsOnly>
      <Card title={msg('Sign in')}>
        <form ref={form} onSubmit={submit} noValidate className="stack" data-testid="sign-in-form">
          {pageError !== null && <ErrorBanner error={pageError} />}
          <Field label={msg('E-mail address')} required error={errors.email}>
            {({ id, describedBy, invalid }) => (
              <input id={id} name="email" type="email" autoComplete="email" value={email} aria-describedby={describedBy}
                aria-invalid={invalid} onChange={(e) => setEmail(e.target.value)} />
            )}
          </Field>
          <Field label={msg('Password')} required error={errors.password}>
            {({ id, describedBy, invalid }) => (
              <input id={id} name="password" type="password" autoComplete="current-password" value={password}
                aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setPassword(e.target.value)} />
            )}
          </Field>
          <div className="row">
            <Button type="submit" variant="primary" icon={LogIn} busy={login.isPending}>{t('Sign in')}</Button>
            <Link to="/forgot-password">{t('Forgot your password?')}</Link>
          </div>
        </form>
        <p>{t('No account yet?')}{' '}<Link to="/register">{t('Register')}</Link></p>
      </Card>
    </AccountsOnly>
  );
}

// --- register -----------------------------------------------------------------------------------------------------

export function RegisterPage() {
  useDocumentTitle(msg('Register'));
  const t = useT();
  const form = useRef<HTMLFormElement>(null);
  const [email, setEmail] = useState('');
  const [name, setName] = useState('');
  const [password, setPassword] = useState('');
  const [repeat, setRepeat] = useState('');
  const [agree, setAgree] = useState(false);
  const [errors, setErrors] = useState<Errors>({});
  useFocusFirstError(errors, form);
  const reg = useMutation({
    mutationFn: () => account.register(email.trim(), name.trim(), password),
    onError: (e) => {
      const f = split(e, ['email', 'display_name', 'password']).field;
      setErrors(f.display_name ? { display_name: f.display_name } : f);
    },
  });
  const submit = (ev: FormEvent) => {
    ev.preventDefault();
    const errs: Errors = {
      email: /^[^@\s]+@[^@\s]+$/.test(email.trim()) ? null : t('Enter an e-mail address.'),
      display_name: name.trim() ? null : t('Enter the name others will see.'),
      password: password.length >= MIN_PASSWORD ? null : t('Use at least {n} characters.', { n: MIN_PASSWORD }),
      repeat: repeat === password ? null : t('The two passwords differ.'),
      agree: agree ? null : t('Read and accept the privacy notice and the terms to register.'),
    };
    setErrors(errs);
    if (Object.values(errs).every((v) => !v)) reg.mutate();
  };
  if (reg.isSuccess) {
    return (
      <AccountsOnly>
        <Card title={msg('Check your inbox')}>
          <Banner tone="success" live title={tx('Registration received')}>{serverText(reg.data.message)}</Banner>
          <p>{t('Open the link in the message to confirm the address; then sign in. The link works once and expires.')}</p>
          <Link to="/sign-in">{t('Sign in')}</Link>
        </Card>
      </AccountsOnly>
    );
  }
  const fieldError = split(reg.error, ['email', 'display_name', 'password']).page;
  return (
    <AccountsOnly>
      <Card title={msg('Register')}>
        {/* D9: the privacy notice and terms are shown before the form, not only linked from it */}
        <Banner tone="info" title={tx('Before you register')}>
          {t('What you save here is kept on this demo server until you delete it, or 30 days after your last sign-in, with a notice 5 days before. The administrator sees counts, never your sequences or results. This is a research prototype, not a diagnostic tool.')}{' '}
          <Link to="/privacy">{t('Privacy notice')}</Link>{' · '}<Link to="/terms">{t('Terms of use')}</Link>
        </Banner>
        <form ref={form} onSubmit={submit} noValidate className="stack" data-testid="register-form">
          {reg.isError && fieldError !== null && <ErrorBanner error={fieldError} />}
          <Field label={msg('E-mail address')} required error={errors.email}>
            {({ id, describedBy, invalid }) => <input id={id} name="email" type="email" autoComplete="email" value={email} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setEmail(e.target.value)} />}
          </Field>
          <Field label={msg('Display name')} required hint={msg('Shown to the members of projects you share.')} error={errors.display_name}>
            {({ id, describedBy, invalid }) => <input id={id} name="display_name" autoComplete="name" maxLength={100} value={name} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setName(e.target.value)} />}
          </Field>
          <Field label={msg('Password')} required hint={msg('At least 12 characters; a common password or one that contains your address is refused.')} error={errors.password}>
            {({ id, describedBy, invalid }) => <input id={id} name="password" type="password" autoComplete="new-password" value={password} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setPassword(e.target.value)} />}
          </Field>
          <Field label={msg('Repeat the password')} required error={errors.repeat}>
            {({ id, describedBy, invalid }) => <input id={id} name="repeat" type="password" autoComplete="new-password" value={repeat} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setRepeat(e.target.value)} />}
          </Field>
          <Field label={msg('Consent')} required error={errors.agree}>
            {({ id, describedBy, invalid }) => (
              <label className="row" htmlFor={id}>
                <input id={id} name="agree" type="checkbox" checked={agree} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setAgree(e.target.checked)} />
                <span>{t('I have read the privacy notice and the terms of use.')}</span>
              </label>
            )}
          </Field>
          <Button type="submit" variant="primary" icon={UserPlus} busy={reg.isPending}>{t('Register')}</Button>
        </form>
        <p>{t('Already registered?')}{' '}<Link to="/sign-in">{t('Sign in')}</Link></p>
      </Card>
    </AccountsOnly>
  );
}

// --- verify, forgot, reset ----------------------------------------------------------------------------------------

export function VerifyPage() {
  useDocumentTitle(msg('Confirm your address'));
  const t = useT();
  const { hash } = useLocation();
  const token = tokenFromHash(hash);
  const verify = useMutation({ mutationFn: (tok: string) => account.verify(tok) });
  const started = useRef(false);
  useEffect(() => {
    if (token && !started.current) {
      started.current = true;
      verify.mutate(token);
      window.history.replaceState(null, '', window.location.pathname);    // do not keep the token in the address bar
    }
  }, [token, verify]);
  return (
    <AccountsOnly>
      <Card title={msg('Confirm your address')}>
        {!token && !verify.isSuccess && !verify.isError && <Banner tone="warn" title={tx('No link')}>{t('Open the link from the message exactly as it was sent.')}</Banner>}
        {verify.isPending && <Skeleton lines={1} label={msg('Confirming')} />}
        {verify.isError && <ErrorBanner error={verify.error} />}
        {verify.isSuccess && (
          <Banner tone="success" live title={tx('Address confirmed')}>
            {t('You can sign in now.')}{' '}<Link to="/sign-in">{t('Sign in')}</Link>
          </Banner>
        )}
      </Card>
    </AccountsOnly>
  );
}

export function ForgotPasswordPage() {
  useDocumentTitle(msg('Forgot your password?'));
  const t = useT();
  const form = useRef<HTMLFormElement>(null);
  const [email, setEmail] = useState('');
  const [errors, setErrors] = useState<Errors>({});
  useFocusFirstError(errors, form);
  const req = useMutation({ mutationFn: () => account.requestReset(email.trim()) });
  const submit = (ev: FormEvent) => {
    ev.preventDefault();
    const errs = { email: /^[^@\s]+@[^@\s]+$/.test(email.trim()) ? null : t('Enter an e-mail address.') };
    setErrors(errs);
    if (!errs.email) req.mutate();
  };
  return (
    <AccountsOnly>
      <Card title={msg('Forgot your password?')}>
        {req.isSuccess ? (
          <Banner tone="success" live title={tx('Request received')}>{req.data.message}</Banner>
        ) : (
          <form ref={form} onSubmit={submit} noValidate className="stack">
            {req.isError && <ErrorBanner error={req.error} />}
            <p>{t('A link to choose a new password is sent to the address of an active account. It works once and expires within an hour.')}</p>
            <Field label={msg('E-mail address')} required error={errors.email}>
              {({ id, describedBy, invalid }) => <input id={id} name="email" type="email" autoComplete="email" value={email} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setEmail(e.target.value)} />}
            </Field>
            <Button type="submit" variant="primary" icon={KeyRound} busy={req.isPending}>{t('Send the link')}</Button>
          </form>
        )}
        <p>{t('If e-mail does not reach you, the administrator can give you a one-time reset code.')}</p>
      </Card>
    </AccountsOnly>
  );
}

export function ResetPasswordPage() {
  useDocumentTitle(msg('Choose a new password'));
  const t = useT();
  const { hash } = useLocation();
  const [token] = useState(() => tokenFromHash(hash));
  useEffect(() => {
    if (token) window.history.replaceState(null, '', window.location.pathname);
  }, [token]);
  const form = useRef<HTMLFormElement>(null);
  const [password, setPassword] = useState('');
  const [repeat, setRepeat] = useState('');
  const [errors, setErrors] = useState<Errors>({});
  useFocusFirstError(errors, form);
  const reset = useMutation({
    mutationFn: () => account.confirmReset(token ?? '', password),
    onError: (e) => setErrors(split(e, ['new_password']).field.new_password ? { password: (e as ApiError).message } : {}),
  });
  const submit = (ev: FormEvent) => {
    ev.preventDefault();
    const errs: Errors = {
      password: password.length >= MIN_PASSWORD ? null : t('Use at least {n} characters.', { n: MIN_PASSWORD }),
      repeat: repeat === password ? null : t('The two passwords differ.'),
    };
    setErrors(errs);
    if (!errs.password && !errs.repeat) reset.mutate();
  };
  return (
    <AccountsOnly>
      <Card title={msg('Choose a new password')}>
        {!token && <Banner tone="warn" title={tx('No link')}>{t('Open the link from the message exactly as it was sent.')}</Banner>}
        {reset.isSuccess ? (
          <Banner tone="success" live title={tx('Password changed')}>
            {t('Every session of the account has ended. Sign in with the new password.')}{' '}<Link to="/sign-in">{t('Sign in')}</Link>
          </Banner>
        ) : token && (
          <form ref={form} onSubmit={submit} noValidate className="stack">
            {reset.isError && !split(reset.error, ['new_password']).field.new_password && <ErrorBanner error={reset.error} />}
            <Field label={msg('New password')} required hint={msg('At least 12 characters; a common password or one that contains your address is refused.')} error={errors.password}>
              {({ id, describedBy, invalid }) => <input id={id} name="password" type="password" autoComplete="new-password" value={password} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setPassword(e.target.value)} />}
            </Field>
            <Field label={msg('Repeat the password')} required error={errors.repeat}>
              {({ id, describedBy, invalid }) => <input id={id} name="repeat" type="password" autoComplete="new-password" value={repeat} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setRepeat(e.target.value)} />}
            </Field>
            <Button type="submit" variant="primary" icon={KeyRound} busy={reset.isPending}>{t('Set the password')}</Button>
          </form>
        )}
      </Card>
    </AccountsOnly>
  );
}

// --- account ------------------------------------------------------------------------------------------------------

const GB = (b: number) => (b >= 1e9 ? `${(b / 1e9).toFixed(1)} GB` : `${(b / 1e6).toFixed(1)} MB`);

function Usage() {
  const t = useT();
  const q = useQuery({ queryKey: ['usage'], queryFn: ({ signal }) => account.usage(signal), retry: false });
  if (q.isPending) return <Skeleton lines={2} />;
  if (q.isError) return <ErrorBanner error={q.error} />;
  const { limits: l, usage: u } = q.data;
  return (
    <dl className="kv panel" data-testid="account-usage">
      <dt>{t('Projects you own')}</dt><dd className="num">{u.projects} / {l.max_projects}</dd>
      <dt>{t('Jobs today')}</dt><dd className="num">{u.jobs_today} / {l.max_jobs_per_day}</dd>
      <dt>{t('Items per job, at most')}</dt><dd className="num">{l.max_items_per_job}</dd>
      <dt>{t('Stored files')}</dt><dd className="num">{GB(u.storage_bytes)} / {GB(l.max_storage_bytes)}</dd>
    </dl>
  );
}

function Invitations() {
  const t = useT();
  const qc = useQueryClient();
  const q = useQuery({ queryKey: ['invitations'], queryFn: ({ signal }) => account.invitations(signal), retry: false });
  const answer = useMutation({
    mutationFn: ({ pid, d }: { pid: string; d: 'accept' | 'decline' }) => account.answerInvitation(pid, d),
    onSuccess: () => { void qc.invalidateQueries({ queryKey: ['invitations'] }); void qc.invalidateQueries({ queryKey: ['projects'] }); },
  });
  if (q.isPending) return <Skeleton lines={2} />;
  if (q.isError) return <ErrorBanner error={q.error} />;
  if (q.data.items.length === 0) return <p className="muted">{t('No invitation is waiting.')}</p>;
  return (
    <ul className="stack" data-testid="invitations">
      {answer.isError && <li><ErrorBanner error={answer.error} /></li>}
      {q.data.items.map((i) => (
        <li key={i.project_id} className="row panel">
          <span><strong>{i.project_name}</strong>{' — '}{t('as {role}, from {who}, {when}', { role: t(ROLE_NAME[i.role] ?? i.role), who: i.invited_by ?? '—', when: fmtDateTime(i.invited_at) })}</span>
          <Button variant="primary" onClick={() => answer.mutate({ pid: i.project_id, d: 'accept' })}>{t('Accept')}</Button>
          <Button onClick={() => answer.mutate({ pid: i.project_id, d: 'decline' })}>{t('Decline')}</Button>
        </li>
      ))}
    </ul>
  );
}

function ChangePassword() {
  const t = useT();
  const form = useRef<HTMLFormElement>(null);
  const [current, setCurrent] = useState('');
  const [next, setNext] = useState('');
  const [errors, setErrors] = useState<Errors>({});
  useFocusFirstError(errors, form);
  const change = useMutation({
    mutationFn: () => account.changePassword(current, next),
    onSuccess: () => { setCurrent(''); setNext(''); setErrors({}); },
    onError: (e) => {
      const f = split(e, ['current_password', 'new_password']).field;
      setErrors({ current: f.current_password ?? null, next: f.new_password ?? null });
    },
  });
  const submit = (ev: FormEvent) => {
    ev.preventDefault();
    const errs: Errors = {
      current: current ? null : t('Enter your current password.'),
      next: next.length >= MIN_PASSWORD ? null : t('Use at least {n} characters.', { n: MIN_PASSWORD }),
    };
    setErrors(errs);
    if (!errs.current && !errs.next) change.mutate();
  };
  return (
    <form ref={form} onSubmit={submit} noValidate className="stack" data-testid="change-password">
      {change.isSuccess && <Banner tone="success" live title={tx('Password changed')}>{t('Your other sessions have ended.')}</Banner>}
      <Field label={msg('Current password')} required error={errors.current}>
        {({ id, describedBy, invalid }) => <input id={id} name="current" type="password" autoComplete="current-password" value={current} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setCurrent(e.target.value)} />}
      </Field>
      <Field label={msg('New password')} required error={errors.next}>
        {({ id, describedBy, invalid }) => <input id={id} name="next" type="password" autoComplete="new-password" value={next} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setNext(e.target.value)} />}
      </Field>
      <Button type="submit" icon={KeyRound} busy={change.isPending}>{t('Change the password')}</Button>
    </form>
  );
}

function DeleteAccount() {
  const t = useT();
  const navigate = useNavigate();
  const reset = useResetSession();
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [plan, setPlan] = useState<Record<string, number> | null>(null);
  const ask = useMutation({
    mutationFn: () => account.deleteMe(password, false),
    onError: (e) => {
      if (e instanceof ApiError && e.code === 'CONFIRMATION_REQUIRED') { setPlan(e.dependencies ?? {}); setError(null); } else setError(e instanceof ApiError ? e.message : t('Something went wrong. Try again.'));
    },
  });
  const confirm = useMutation({
    mutationFn: () => account.deleteMe(password, true),
    onSuccess: async () => { await reset(); navigate('/', { replace: true }); },
  });
  return (
    <div className="stack" data-testid="delete-account">
      <p>{t('Deleting the account cannot be undone. Projects you own pass to their longest-standing editor; a project without an editor is deleted with its files.')}</p>
      <Field label={msg('Password')} required error={error}>
        {({ id, describedBy, invalid }) => <input id={id} name="delete-password" type="password" autoComplete="current-password" value={password} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => { setPassword(e.target.value); setPlan(null); }} />}
      </Field>
      {plan === null ? (
        <Button variant="danger" icon={Trash2} busy={ask.isPending} disabled={!password} onClick={() => ask.mutate()}>{t('Delete my account…')}</Button>
      ) : (
        <div role="alertdialog" aria-labelledby="del-title" className="panel stack">
          <h3 id="del-title">{t('Delete the account for good?')}</h3>
          <ul>
            <li>{t('Projects passed to an editor: {n}', { n: plan.projects_transferred ?? 0 })}</li>
            <li>{t('Projects deleted with their files: {n}', { n: plan.projects_deleted ?? 0 })}</li>
            <li>{t('Projects of others you leave: {n}', { n: plan.memberships ?? 0 })}</li>
          </ul>
          {confirm.isError && <ErrorBanner error={confirm.error} />}
          <div className="row">
            <Button variant="danger" busy={confirm.isPending} onClick={() => confirm.mutate()}>{t('Delete for good')}</Button>
            <Button onClick={() => setPlan(null)}>{t('Keep the account')}</Button>
          </div>
        </div>
      )}
    </div>
  );
}

export function AccountPage() {
  useDocumentTitle(msg('Your account'));
  const t = useT();
  const me = useMe();
  if (me.isPending) return <Skeleton lines={4} />;
  if (me.data?.kind === 'local') return <Navigate to="/" replace />;
  if (me.data?.kind !== 'user') return <Navigate to="/sign-in?next=%2Faccount" replace />;
  const u = me.data.me;
  return (
    <div className="stack" data-testid="account-page">
      <h1>{t('Your account')}</h1>
      <dl className="kv panel">
        <dt>{t('Name')}</dt><dd>{u.display_name}</dd>
        <dt>{t('E-mail address')}</dt><dd>{u.email}</dd>
        <dt>{t('Role')}</dt><dd>{t(ROLE_NAME[u.role] ?? u.role)}</dd>
      </dl>
      <section aria-labelledby="acc-inv"><h2 id="acc-inv">{t('Invitations')}</h2><Invitations /></section>
      <section aria-labelledby="acc-use"><h2 id="acc-use">{t('Limits and usage')}</h2><Usage /></section>
      <section aria-labelledby="acc-pw"><h2 id="acc-pw">{t('Password')}</h2><ChangePassword /></section>
      <section aria-labelledby="acc-del"><h2 id="acc-del">{t('Delete the account')}</h2><DeleteAccount /></section>
    </div>
  );
}
