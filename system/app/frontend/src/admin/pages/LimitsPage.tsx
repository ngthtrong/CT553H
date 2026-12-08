import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { account } from '../../api/client';
import type { InstanceSettings } from '../../api/types';
import { ErrorBanner } from '../../components/ErrorBanner';
import { Banner, Button, Field } from '../../components/ui';
import { useDocumentTitle } from '../../lib/hooks';
import { msg, useT } from '../../i18n';
import { Async, PageHead } from '../common';
import { QUOTA_FIELDS } from './AccountsPage';

function SettingsForm({ initial }: { initial: InstanceSettings }) {
  const t = useT();
  const qc = useQueryClient();
  const [draft, setDraft] = useState<InstanceSettings | null>(null);
  const save = useMutation({ mutationFn: (s: InstanceSettings) => account.adminSetSettings(s), onSuccess: (s) => { qc.setQueryData(['admin-settings'], s); setDraft(null); } });
  const cur = draft ?? initial;
  const num = (v: string) => (/^\d+$/.test(v) ? Number(v) : NaN);
  const valid = [cur.account_cap, ...Object.values(cur.default_quota)].every((n) => Number.isInteger(n) && n >= 0);
  return (
    <form className="stack panel" data-testid="admin-settings" onSubmit={(e) => { e.preventDefault(); if (valid) save.mutate(cur); }} noValidate>
      {save.isError && <ErrorBanner error={save.error} />}
      {save.isSuccess && !draft && <Banner tone="success" live title={t('Saved')}>{t('The new limits apply to the next request.')}</Banner>}
      <div className="form-grid">
        <Field label={t('Account cap')} hint={t('Registration closes while this many accounts exist.')} error={Number.isInteger(cur.account_cap) ? null : t('Use a whole number.')}>
          {({ id, describedBy, invalid }) => <input id={id} name="account_cap" inputMode="numeric" value={Number.isNaN(cur.account_cap) ? '' : String(cur.account_cap)} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setDraft({ ...cur, account_cap: num(e.target.value) })} />}
        </Field>
        {QUOTA_FIELDS.map(({ key, label }) => (
          <Field key={key} label={t('Default: {what}', { what: t(label) })} error={Number.isInteger(cur.default_quota[key]) ? null : t('Use a whole number.')}>
            {({ id, describedBy, invalid }) => <input id={id} name={`default-${key}`} inputMode="numeric" value={Number.isNaN(cur.default_quota[key]) ? '' : String(cur.default_quota[key])} aria-describedby={describedBy} aria-invalid={invalid} onChange={(e) => setDraft({ ...cur, default_quota: { ...cur.default_quota, [key]: num(e.target.value) } })} />}
          </Field>
        ))}
      </div>
      <Button type="submit" variant="primary" busy={save.isPending} disabled={!draft || !valid}>{t('Save settings')}</Button>
    </form>
  );
}

/** FR-85, FR-86: the account cap and the defaults every new account starts from. Per-person limits are on the Accounts page. */
export function LimitsPage() {
  useDocumentTitle(msg('Limits'));
  const t = useT();
  const q = useQuery({ queryKey: ['admin-settings'], queryFn: ({ signal }) => account.adminSettings(signal), retry: false });
  return (
    <div className="stack">
      <PageHead title={t('Registration and default limits')} lead={t('How many accounts may exist and what each starts with. Change one person’s limits from the Accounts page.')} />
      <Async q={q} lines={3}>{(s) => <SettingsForm initial={s} />}</Async>
    </div>
  );
}
