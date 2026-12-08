import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { account } from '../../api/client';
import type { AdminUsage } from '../../api/types';
import { TableScroll } from '../../components/ui';
import { useDocumentTitle } from '../../lib/hooks';
import { msg, useT } from '../../i18n';
import { Async, PageHead } from '../common';

type Day = AdminUsage['days'][number];
const SERIES: { key: keyof Omit<Day, 'date'>; label: string }[] = [
  { key: 'logins', label: msg('Sign-ins') },
  { key: 'jobs', label: msg('Jobs submitted') },
  { key: 'registrations', label: msg('Registrations') },
  { key: 'failed_logins', label: msg('Failed sign-ins') },
];

/** One bar per day; the table below carries every number, so the chart is never the only way to read one. */
function DayBars({ days, field, label }: { days: Day[]; field: keyof Omit<Day, 'date'>; label: string }) {
  const t = useT();
  const max = Math.max(1, ...days.map((d) => d[field]));
  const w = 18, gap = 6, h = 64;
  const total = days.reduce((n, d) => n + d[field], 0);
  return (
    <figure className="admin-bars">
      <figcaption>{label} <span className="muted num">{t('{n} in total', { n: total })}</span></figcaption>
      <svg role="img" aria-label={t('{label} per day, {n} in total', { label, n: total })} viewBox={`0 0 ${days.length * (w + gap)} ${h}`} preserveAspectRatio="none">
        {days.map((d, i) => {
          const bar = Math.round((d[field] / max) * (h - 4));
          return <rect key={d.date} x={i * (w + gap)} y={h - bar - 1} width={w} height={Math.max(bar, d[field] > 0 ? 2 : 0)} rx="2" className="admin-bars__bar" />;
        })}
        <line x1="0" x2={days.length * (w + gap)} y1={h - 0.5} y2={h - 0.5} className="admin-bars__axis" />
      </svg>
      <div className="admin-bars__range" aria-hidden="true"><span>{days[0]?.date.slice(5)}</span><span>{days[days.length - 1]?.date.slice(5)}</span></div>
    </figure>
  );
}

/** D3-C: counts per UTC day from the audit log and the job table. Names, addresses and inputs are not in it. */
export function UsagePage() {
  useDocumentTitle(msg('Usage'));
  const t = useT();
  const [days, setDays] = useState(14);
  const q = useQuery({ queryKey: ['admin-usage', days], queryFn: ({ signal }) => account.adminUsage(days, signal), retry: false, placeholderData: (p) => p });
  return (
    <div className="stack">
      <PageHead title={t('Usage')} lead={t('What happened each day (UTC): sign-ins, registrations and submitted jobs.')}
        actions={
          <label className="ui-field admin-inline">
            <span className="ui-field__label">{t('Period')}</span>
            <select className="ui-select" value={days} onChange={(e) => setDays(Number(e.target.value))}>
              <option value={7}>{t('Last 7 days')}</option><option value={14}>{t('Last 14 days')}</option><option value={30}>{t('Last 30 days')}</option><option value={90}>{t('Last 90 days')}</option>
            </select>
          </label>
        } />
      <Async q={q} lines={5}>
        {(d) => (
          <>
            <div className="admin-bars-grid">{SERIES.map((s) => <DayBars key={s.key} days={d.days} field={s.key} label={t(s.label)} />)}</div>
            <TableScroll label={t('{name}, scrollable', { name: t('Usage') })}>
              <table className="data" data-testid="admin-usage"><caption className="visually-hidden">{t('Usage')}</caption>
                <thead><tr><th scope="col">{t('Date')}</th>{SERIES.map((s) => <th key={s.key} scope="col" className="num">{t(s.label)}</th>)}<th scope="col" className="num">{t('Locked out')}</th><th scope="col" className="num">{t('Deleted')}</th></tr></thead>
                <tbody>{[...d.days].reverse().map((r) => (
                  <tr key={r.date}><th scope="row">{r.date}</th>{SERIES.map((s) => <td key={s.key} className="num">{r[s.key]}</td>)}<td className="num">{r.lockouts}</td><td className="num">{r.deletions}</td></tr>
                ))}</tbody>
              </table>
            </TableScroll>
          </>
        )}
      </Async>
    </div>
  );
}
