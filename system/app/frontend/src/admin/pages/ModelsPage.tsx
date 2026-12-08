import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { RefreshCw } from 'lucide-react';
import { api } from '../../api/client';
import type { AdminStatus } from '../../api/types';
import { ErrorBanner } from '../../components/ErrorBanner';
import { Button, StatusPill, TableScroll } from '../../components/ui';
import { useDocumentTitle } from '../../lib/hooks';
import { msg, useT } from '../../i18n';
import { Async, PageHead } from '../common';

type Models = { default_model_id: string | null; default_source: string | null; gate_model_id: string | null; loaded: { model_id: string; kind: string; weights_sha256: string; expected_tile_seconds: number | null }[]; not_loaded: { model_id: string; reason: string }[] };

/** Read-only: which model serves and why another does not. The only action re-checks hashes; it never changes the serving model (CON-9). */
export function ModelsPage() {
  useDocumentTitle(msg('Models'));
  const t = useT();
  const qc = useQueryClient();
  const q = useQuery({ queryKey: ['admin-status'], queryFn: ({ signal }) => api.adminStatus(signal), retry: false, refetchInterval: 10_000 });
  const reload = useMutation({ mutationFn: () => api.reloadRegistry(), onSuccess: (s) => { qc.setQueryData(['admin-status'], s); void qc.invalidateQueries({ queryKey: ['models'] }); } });
  return (
    <div className="stack">
      <PageHead title={t('Models')} lead={t('Which model answers requests and the hash of its weights. The serving model is a configuration with a record behind it; it is not changed here.')}
        actions={<Button icon={RefreshCw} busy={reload.isPending} onClick={() => reload.mutate()}>{t('Reload models and check hashes')}</Button>} />
      {reload.isError && <ErrorBanner error={reload.error} />}
      <Async q={q} lines={5}>
        {(s: AdminStatus) => {
          const models = s.models as Models;
          return (
            <section aria-labelledby="adm-models">
              <h2 id="adm-models" className="visually-hidden">{t('Models')}</h2>
              <p>{t('Default')}{' '}<code>{models.default_model_id ?? t('none')}</code> ({t('source')} {models.default_source ?? '—'}) · {t('gate')} <code>{models.gate_model_id ?? t('none')}</code></p>
              <TableScroll label={t('{name}, scrollable', { name: t('Models') })}>
                <table className="data" data-testid="admin-models"><caption className="visually-hidden">{t('Models')}</caption>
                  <thead><tr><th scope="col">{t('Model')}</th><th scope="col">{t('State')}</th><th scope="col">{t('Kind')}</th><th scope="col" className="num">{t('s per tile')}</th><th scope="col">{t('Weights SHA-256')}</th></tr></thead>
                  <tbody>
                    {models.loaded.map((m) => <tr key={m.model_id}><th scope="row">{m.model_id}</th><td><StatusPill status="completed" label={t('serving')} /></td><td>{m.kind}</td><td className="num">{m.expected_tile_seconds ?? '—'}</td><td className="mono">{m.weights_sha256.slice(0, 16)}…</td></tr>)}
                    {models.not_loaded.map((m) => <tr key={m.model_id}><th scope="row">{m.model_id}</th><td><StatusPill status="failed" label={t('not serving')} /></td><td colSpan={3}>{m.reason}</td></tr>)}
                  </tbody>
                </table>
              </TableScroll>
            </section>
          );
        }}
      </Async>
    </div>
  );
}
