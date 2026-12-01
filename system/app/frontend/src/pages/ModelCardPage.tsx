import { Fragment, type ReactNode } from 'react';
import { Link, useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../api/client';
import { ErrorBanner } from '../components/ErrorBanner';
import { Explain } from '../components/Explain';
import { useDocumentTitle } from '../lib/hooks';
import { prettyEvent, prettyEvidence } from '../lib/labels';
import { msg, useT } from '../i18n';

/** Flatten a free-form metrics object into rows of (path, value). Numbers are shown as the API sent them. */
export function flattenMetrics(value: unknown, path = ''): { key: string; value: string }[] {
  if (value === null || value === undefined) return [];
  if (Array.isArray(value)) {
    if (value.every((v) => typeof v === 'number')) return [{ key: path, value: `[${value.join(', ')}]` }];
    return value.flatMap((v, i) => flattenMetrics(v, `${path}[${i}]`));
  }
  if (typeof value === 'object') {
    return Object.entries(value as Record<string, unknown>).flatMap(([k, v]) => flattenMetrics(v, path ? `${path}.${k}` : k));
  }
  return [{ key: path, value: String(value) }];
}

/**
 * Where a number came from (`source_file`, `curve_source_file`, `source_sha256`, …) is provenance, not a metric.
 * It is folded behind "?" on the model card instead of filling rows of the performance table (29 Nov 2026).
 */
export function isProvenanceKey(key: string): boolean {
  const leaf = key.split('.').at(-1) ?? key;
  return /(^|_)source_(file|sha256)$/.test(leaf);
}

/**
 * A metric as read, shortened for the table only (30 Nov 2026): a decimal with more than four digits after the point
 * is shown to four significant digits; the exact value stays in the cell's title and in the API record.
 */
export function fmtMetricValue(value: string): string {
  const one = (v: string) => (/^-?\d+\.\d{5,}(e-?\d+)?$/i.test(v.trim()) ? String(Number(Number(v).toPrecision(4))) : v.trim());
  const m = /^\[(.*)\]$/.exec(value);
  return m ? `[${m[1]!.split(',').map(one).join(', ')}]` : one(value);
}

/** Consecutive metrics that share their first key segment, so a family of contrasts reads as one block. */
function groupMetrics(rows: { key: string; value: string }[]): { group: string; rows: { key: string; value: string }[] }[] {
  const out: { group: string; rows: { key: string; value: string }[] }[] = [];
  for (const r of rows) {
    const group = r.key.split('.')[0] ?? r.key;
    const last = out.at(-1);
    if (last && last.group === group) last.rows.push(r);
    else out.push({ group, rows: [r] });
  }
  return out;
}

function inline(text: string): ReactNode[] {
  return text.split(/(\*\*[^*]+\*\*|`[^`]+`)/).map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) return <strong key={i}>{part.slice(2, -2)}</strong>;
    if (part.startsWith('`') && part.endsWith('`') && part.length > 2) return <code key={i}>{part.slice(1, -1)}</code>;
    return part;
  });
}

/**
 * Minimal safe renderer for card_markdown: headings, bullet lists, paragraphs, **bold** and `code`.
 * Everything is built as React nodes, so no HTML in the text is ever interpreted.
 */
export function SimpleMarkdown({ text }: { text: string }) {
  const out: ReactNode[] = [];
  let list: string[] = [];
  let para: string[] = [];
  const flushList = () => {
    if (list.length) {
      out.push(<ul key={`u${out.length}`}>{list.map((l, i) => <li key={i}>{inline(l)}</li>)}</ul>);
      list = [];
    }
  };
  const flushPara = () => {
    if (para.length) {
      out.push(<p key={`p${out.length}`}>{inline(para.join(' '))}</p>);
      para = [];
    }
  };
  for (const line of text.split(/\r?\n/)) {
    const h = /^(#{1,4})\s+(.*)$/.exec(line);
    const li = /^\s*[-*]\s+(.*)$/.exec(line);
    if (li?.[1] !== undefined) {
      flushPara();
      list.push(li[1]);
    } else if (h?.[2] !== undefined) {
      flushPara();
      flushList();
      out.push(<h3 key={`h${out.length}`}>{inline(h[2])}</h3>);
    } else if (line.trim() === '') {
      flushPara();
      flushList();
    } else {
      flushList();
      para.push(line.trim());
    }
  }
  flushPara();
  flushList();
  return <>{out}</>;
}

/** `/model` shows the default effect model; `/model/:id` any registered model (plan-system 1.1). */
export function ModelCardPage() {
  const t = useT();
  useDocumentTitle(t('Model card'));
  const { id: routeId } = useParams();
  const models = useQuery({ queryKey: ['models'], queryFn: ({ signal }) => api.listModels(signal), retry: false, staleTime: 30_000 });
  const defaultId = routeId ?? models.data?.items.find((m) => m.is_default && m.role === 'effect')?.model_id ?? models.data?.items.find((m) => m.is_default)?.model_id;
  const card = useQuery({
    queryKey: ['model', defaultId],
    queryFn: ({ signal }) => api.getModel(defaultId!, signal),
    enabled: defaultId !== undefined,
    retry: false,
    staleTime: 300_000,
  });

  if (models.isError) return <><h1>{t('Model card')}</h1><ErrorBanner error={models.error} onRetry={() => void models.refetch()} /></>;
  if (models.isPending || (defaultId !== undefined && card.isPending)) return <p role="status" aria-live="polite">{t('Loading the model card…')}</p>;
  if (card.isError) return <><h1>{t('Model card')}</h1><ErrorBanner error={card.error} onRetry={() => void card.refetch()} /></>;
  if (!card.data) return <><h1>{t('Model card')}</h1><p>{t('No model is registered.')}</p></>;

  const m = card.data;
  const allMetrics = flattenMetrics(m.metrics);
  const metrics = allMetrics.filter((r) => !isProvenanceKey(r.key));
  const calibration = m.calibration ? flattenMetrics(m.calibration).filter((r) => !isProvenanceKey(r.key)) : [];
  const sources = [
    { key: 'metrics_source_file', value: m.metrics_source_file },
    ...allMetrics.filter((r) => isProvenanceKey(r.key)),
    ...(m.calibration ? flattenMetrics(m.calibration).filter((r) => isProvenanceKey(r.key)) : []),
  ].filter((r, i, a) => r.value && a.findIndex((x) => x.key === r.key && x.value === r.value) === i);
  return (
    <>
      <h1>{t('Model')} <code>{m.model_id}</code></h1>
      <p>
        {t('Status:')} <strong>{m.status}</strong>
        {m.is_default ? ` (${t('default')})` : ''} · {t('role:')} {m.role}
        {m.serving ? ` · ${t('serving')}` : ` · ${t('not serving')}${m.not_serving_reason ? `: ${m.not_serving_reason}` : ''}`}
        {m.kind ? ` · ${t('kind:')} ${m.kind}` : ''}
        {m.frozen_at ? ` · ${t('frozen {date}', { date: m.frozen_at })}` : ''}
      </p>
      <dl className="card">
        <dt><strong>{t('What it predicts')}</strong></dt>
        <dd>{t('{event} in the GPS assay (Zhang et al. 2023)', { event: prettyEvent(m.event_definition) })}</dd>
        <dt><strong>{t('Domain')}</strong></dt>
        <dd>{m.domain_description}</dd>
        <dt><strong>{t('Evidence')}</strong></dt>
        <dd>{prettyEvidence(m.evidence_label)}</dd>
        <dt><strong>{t('Weights SHA-256')}</strong></dt>
        <dd><code>{m.weights_sha256}</code></dd>
      </dl>

      {m.dome && (
        <section aria-labelledby="dome-h" data-testid="dome-summary">
          <h2 id="dome-h">{t('DOME summary')}</h2>
          <p className="muted">
            <Explain testId="dome-explain" label={t('Data, Optimization, Model, Evaluation')}>
              {t('The reporting headings recommended for machine learning in biology (Walsh et al., Nature Methods 18, 2021). Each line is copied from the record of this model; “not recorded” means the record does not hold it, not that it is zero or absent.')}
            </Explain>
          </p>
          <div className="dome-grid">
            {([['data', msg('Data')], ['optimization', msg('Optimization')], ['model', msg('Model')], ['evaluation', msg('Evaluation')]] as const).map(([k, title]) => (
              <section key={k} className="panel" aria-labelledby={`dome-${k}`} data-testid={`dome-${k}`}>
                <h3 id={`dome-${k}`} className="panel__title">{t(title)}</h3>
                <dl className="kv">
                  {m.dome![k].map((it) => (
                    <Fragment key={it.label}>
                      <dt>{t(it.label)}</dt>
                      <dd className={it.value === 'not recorded' ? 'muted' : undefined}>{it.value === 'not recorded' ? t('not recorded') : it.value}</dd>
                    </Fragment>
                  ))}
                </dl>
              </section>
            ))}
          </div>
        </section>
      )}

      <h2>{t('Performance')}</h2>
      <p className="muted" data-testid="metrics-sources">
        <Explain testId="metrics-sources-explain" label={t('Where these numbers come from')}>
          {t('Values are read from the API. Result files of the research record:')}{' '}
          {sources.map((r, i) => <span key={r.key}>{i > 0 ? '; ' : ''}{r.key} <code>{r.value}</code></span>)}.
        </Explain>
      </p>
      {metrics.length === 0 ? <p>{t('No metrics are registered for this model.')}</p> : (
        <div className="table-wrap" tabIndex={0} role="region" aria-label={t('Metrics of the model, scrollable')}><table className="data" data-testid="metrics-table">
          <caption className="visually-hidden">{t('Metrics of the model')}</caption>
          <thead><tr><th scope="col">{t('Metric')}</th><th scope="col">{t('Value')}</th></tr></thead>
          <tbody>{groupMetrics(metrics).map((g) => (
            <Fragment key={g.group}>
              {g.rows.length > 2 && <tr className="metrics-group"><th scope="rowgroup" colSpan={2}>{g.group}</th></tr>}
              {g.rows.map((r) => <tr key={r.key}><th scope="row" className="metrics-key">{r.key}</th><td title={r.value}>{fmtMetricValue(r.value)}</td></tr>)}
            </Fragment>
          ))}</tbody>
        </table></div>
      )}
      {calibration.length > 0 && (
        <>
          <h2>{t('Calibration')}</h2>
          <div className="table-wrap" tabIndex={0} role="region" aria-label={t('Calibration, scrollable')}><table className="data">
            <caption className="visually-hidden">{t('Calibration of the probability')}</caption>
            <thead><tr><th scope="col">{t('Item')}</th><th scope="col">{t('Value')}</th></tr></thead>
            <tbody>{calibration.map((r) => <tr key={r.key}><th scope="row" className="metrics-key">{r.key}</th><td title={r.value}>{fmtMetricValue(r.value)}</td></tr>)}</tbody>
          </table></div>
        </>
      )}

      <h2>{t('Trained on')}</h2>
      <ul>
        {m.trained_on_sources.map((s) => (
          <li key={s.source_id}>{s.name} ({s.version}) — {s.license_name}. {s.attribution_text}</li>
        ))}
      </ul>

      <h2>{t('Description and limitations')}</h2>
      <div className="card" data-testid="card-markdown"><SimpleMarkdown text={prettyEvidence(prettyEvent(m.card_markdown))} /></div>

      <h2>{t('Sources not used')}</h2>
      <p className="muted">{t('Examined and deliberately neither served nor used to train this model.')}</p>
      {m.not_used_sources.length === 0 ? <p>{t('None.')}</p> : (
        <ul data-testid="not-used-sources">
          {m.not_used_sources.map((x) => (
            <li key={x.source_id}><strong>{x.name}</strong>: {x.reason}</li>
          ))}
        </ul>
      )}

      <h2>{t('Registered models')}</h2>
      <div className="table-wrap" tabIndex={0} role="region" aria-label={t('Registered models, scrollable')}><table className="data">
        <caption className="visually-hidden">{t('Registered models and their status')}</caption>
        <thead><tr><th scope="col">{t('Model')}</th><th scope="col">{t('Role')}</th><th scope="col">{t('Kind')}</th><th scope="col">{t('Status')}</th><th scope="col">{t('Serving')}</th><th scope="col">{t('Default')}</th></tr></thead>
        <tbody>
          {models.data.items.map((x) => (
            <tr key={x.model_id}>
              <th scope="row">{x.model_id === m.model_id ? x.model_id : <Link to={`/model/${encodeURIComponent(x.model_id)}`}>{x.model_id}</Link>}</th>
              <td>{x.role}</td><td>{x.kind ?? ''}</td><td>{x.status}</td>
              <td>{x.serving ? t('yes') : `${t('no')}${x.not_serving_reason ? ` (${x.not_serving_reason})` : ''}`}</td>
              <td>{x.is_default ? t('yes') : t('no')}</td>
            </tr>
          ))}
        </tbody>
      </table></div>
    </>
  );
}
