import { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { ApiError, ERROR_HINTS } from '../api/errors';
import { api } from '../api/client';
import { useT } from '../i18n';

function useCountdown(seconds: number | null): number {
  const [left, setLeft] = useState(seconds ?? 0);
  useEffect(() => {
    setLeft(seconds ?? 0);
    if (!seconds) return undefined;
    const t = setInterval(() => setLeft((s) => (s > 0 ? s - 1 : 0)), 1000);
    return () => clearInterval(t);
  }, [seconds]);
  return left;
}

/** Maps an error to the message of ui-design §3.4. The server message is shown first, then a client hint. */
export function ErrorBanner({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const t = useT();
  const err = error instanceof ApiError ? error : null;
  const left = useCountdown(err?.code === 'RATE_LIMITED' ? (err.retryAfter ?? 30) : null);
  const unavailable = err?.code === 'SERVICE_UNAVAILABLE' || err?.code === 'NETWORK';

  // While the service is unavailable, poll /healthz every 10 s and offer a retry as soon as it answers.
  const health = useQuery({
    queryKey: ['healthz'],
    queryFn: ({ signal }) => api.health(signal),
    enabled: unavailable,
    refetchInterval: 10_000,
    retry: false,
    gcTime: 0,
  });

  if (!err) {
    return (
      <div className="banner danger" role="alert">
        <span className="label">{t('Error')}</span>{' '}{t('Something went wrong. Try again.')}
      </div>
    );
  }

  const hint = ERROR_HINTS[err.code];

  if (err.code === 'RATE_LIMITED') {
    return (
      <div className="banner danger" role="alert">
        <span className="label">{t('Error')}</span>{' '}{t(left === 1 ? 'Too many requests. Try again in {n} second.' : 'Too many requests. Try again in {n} seconds.', { n: left })}
        {onRetry && (
          <>
            {' '}
            <button type="button" onClick={onRetry} disabled={left > 0}>
              {t('Try again')}
            </button>
          </>
        )}
      </div>
    );
  }

  if (err.code === 'RUN_EXPIRED') {
    return (
      <div className="banner" role="alert">
        <span className="label">{t('Expired')}</span>{' '}{t('This shared result has expired.')}
      </div>
    );
  }

  if (err.code === 'SERVICE_UNAVAILABLE') {
    const ready = health.data?.status === 'ok';
    return (
      <div className="banner danger" role="alert">
        <span className="label">{t('Error')}</span>{' '}{t('The service is not ready (model or database unavailable).')}{' '}
        {ready ? (
          <>
            {t('It seems to be back.')}{' '}
            <button type="button" className="link" onClick={onRetry}>
              {t('Retry')}
            </button>
          </>
        ) : (
          <span className="muted">{t('Checking every 10 seconds.')}</span>
        )}
      </div>
    );
  }

  return (
    <div className="banner danger" role="alert">
      <span className="label">{t('Error')}</span>{' '}
      {t(err.message)}
      {hint && <> {t(hint)}</>}
      {err.requestId && (
        <span className="muted">
          {' '}
          ({t('reference {id}', { id: err.requestId })})
        </span>
      )}
      {onRetry && err.code === 'NETWORK' && (
        <>
          {' '}
          <button type="button" className="link" onClick={onRetry}>
            {t('Retry')}
          </button>
        </>
      )}
    </div>
  );
}
