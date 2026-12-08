import type { ReactNode } from 'react';
import type { UseQueryResult } from '@tanstack/react-query';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { ApiError } from '../api/errors';
import { ErrorBanner } from '../components/ErrorBanner';
import { Banner, IconButton, Skeleton } from '../components/ui';
import { tx } from '../i18n';

/** What every console page shows while its query loads or after it fails; the local-only refusal gets its own words. */
export function Async<T>({ q, children, lines = 4, label }: { q: UseQueryResult<T>; children: (data: T) => ReactNode; lines?: number; label?: string }) {
  if (q.isPending) return <Skeleton lines={lines} label={label ?? tx('Loading')} />;
  if (q.isError) {
    const local = q.error instanceof ApiError && q.error.code === 'LOCAL_ONLY';
    return local
      ? <Banner tone="warn" title={tx('Only on this computer')}>{q.error.message}</Banner>
      : <ErrorBanner error={q.error} onRetry={() => void q.refetch()} />;
  }
  return <>{children(q.data)}</>;
}

/** Title block of a console page: the title, one line of purpose, and the page's own actions on the right. */
export function PageHead({ title, lead, actions }: { title: string; lead?: ReactNode; actions?: ReactNode }) {
  return (
    <div className="page-head">
      <div>
        <h1>{title}</h1>
        {lead && <p>{lead}</p>}
      </div>
      {actions && <div className="page-head__actions">{actions}</div>}
    </div>
  );
}

/** Previous/next over a server-side page; shows nothing when everything fits on one page. */
export function ServerPager({ offset, limit, total, onOffset, caption }: { offset: number; limit: number; total: number; onOffset: (o: number) => void; caption: string }) {
  if (total <= limit) return null;
  const page = Math.floor(offset / limit) + 1;
  const pages = Math.ceil(total / limit);
  return (
    <nav className="ui-pager" aria-label={tx('{caption}: pages', { caption })}>
      <IconButton icon={ChevronLeft} label={tx('Previous page')} disabled={offset === 0} onClick={() => onOffset(Math.max(0, offset - limit))} />
      <span className="num">{tx('Page {n} of {total} · {rows} rows', { n: page, total: pages, rows: total })}</span>
      <IconButton icon={ChevronRight} label={tx('Next page')} disabled={offset + limit >= total} onClick={() => onOffset(offset + limit)} />
    </nav>
  );
}

export const MB = (b: number | null | undefined) => (b === null || b === undefined ? 'unknown' : `${(b / 1e6).toFixed(1)} MB`);

/** A labelled value in the overview grid; `tone` marks what needs attention in words as well as colour. */
export function Tile({ label, children, tone = 'ok', note }: { label: string; children: ReactNode; tone?: 'ok' | 'warn' | 'bad'; note?: ReactNode }) {
  return (
    <section className={`admin-tile admin-tile--${tone}`} aria-label={label}>
      <h2>{label}</h2>
      {tone !== 'ok' && <span className="admin-tile__flag">{tone === 'bad' ? tx('Act') : tx('Watch')}</span>}
      <div className="admin-tile__value">{children}</div>
      {note && <p className="admin-tile__note">{note}</p>}
    </section>
  );
}
