import { useQuery } from '@tanstack/react-query';
import { api } from '../api/client';
import { ClinvarSnapshotPanel } from '../components/ClinvarSnapshotPanel';
import { ErrorBanner } from '../components/ErrorBanner';
import { useDocumentTitle } from '../lib/hooks';
import { msg, tx } from '../i18n';

export function AboutPage() {
  useDocumentTitle(msg('About and data'));
  const q = useQuery({ queryKey: ['sources'], queryFn: ({ signal }) => api.listSources(signal), retry: false, staleTime: 300_000 });
  return (
    <>
      <h1>{tx('About and data sources')}</h1>
      <h2>{tx('What this tool is not')}</h2>
      <p>
        {tx('This is a research prototype. It predicts the effect of single amino-acid substitutions on the stability index of one assay (GPS, Zhang et al. 2023). It gives no diagnosis, no risk of disease and no statement on what causes a disease. A probability shown here is the probability of the assay event stated next to it.')}
      </p>
      <h2>{tx('Privacy')}</h2>
      <p>
        {tx('A typed sequence is used to compute the prediction and is not written to the address, to the browser storage or to the server logs. A sequence is stored on this computer only when you save an analysis, submit a job or import data into a project, and it stays there until you delete it. The interface sends your input to no other service.')}
      </p>
      <h2>{tx('ClinVar version in use')}</h2>
      <p className="muted">
        {tx('Annotations come from one loaded ClinVar file. A newer file can be loaded beside it and compared before it is put in use; saved analyses keep the annotations that were stored with them, whatever is loaded later.')}
      </p>
      <ClinvarSnapshotPanel />

      <h2>{tx('Data sources and licences')}</h2>
      {q.isPending && <p role="status" aria-live="polite">{tx('Loading the sources…')}</p>}
      {q.isError && <ErrorBanner error={q.error} onRetry={() => void q.refetch()} />}
      {q.isSuccess && (
        <div className="table-wrap table-wrap--flow" tabIndex={0} role="region" aria-label={tx('Data sources, scrollable')}>
          <table className="data data--prose" data-testid="sources-table">
            <caption className="visually-hidden">{tx('Data sources, versions, licences and required attribution')}</caption>
            <thead>
              <tr>
                <th scope="col">{tx('Source')}</th><th scope="col">{tx('Version')}</th><th scope="col">{tx('Licence')}</th>
                <th scope="col">{tx('Attribution')}</th><th scope="col">{tx('Notice')}</th>
              </tr>
            </thead>
            <tbody>
              {q.data.items.map((s) => (
                <tr key={s.source_id}>
                  <th scope="row">{s.url ? <a href={s.url} rel="noreferrer noopener">{s.name}</a> : s.name}</th>
                  <td>{s.version}</td>
                  <td>{s.license_name}</td>
                  <td>{s.attribution_text}</td>
                  <td>{s.disclaimer_text ?? ''}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <h2>{tx('How to cite')}</h2>
      <p>
        {tx('Cite the data sources above and the thesis that describes this tool. Cite the model by the identifier on the result page (model id and weights SHA-256), because results can differ between model versions.')}
      </p>
    </>
  );
}
