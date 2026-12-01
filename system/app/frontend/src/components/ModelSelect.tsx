import { useState } from 'react';
import { Link } from 'react-router-dom';
import type { ModelSummary } from '../api/types';
import { describeEstimate, effectModels, estimate, fmtPerTile, resolveModel, SLOW_SECONDS, useModels, type Estimate } from '../lib/models';
import { Button, Dialog, Field } from './ui';
import { useT } from '../i18n';

/**
 * Model picker (plan-system 1.1). Lists every effect model; one that does not serve is shown but cannot be chosen, with
 * its reason. The empty value means "the service default", so a request without a choice names no model.
 */
export function ModelSelect({ value, onChange, label, testId = 'model-select' }: {
  value: string | undefined;
  onChange: (id: string | undefined) => void;
  label?: string;
  testId?: string;
}) {
  const models = useModels();
  const t = useT();
  const eff = effectModels(models.data?.items);
  const def = eff.find((m) => m.is_default);
  const chosen = resolveModel(models.data?.items, value);
  const notServing = eff.filter((m) => !m.serving);
  const per = estimate(chosen, 1);
  if (models.isError || (models.data && eff.length === 0)) return null;
  return (
    <div className="stack" data-testid={testId}>
      <Field
        label={label ?? t('Model')}
        hint={
          <>
            {chosen ? <>{t('Scored with')} <code>{chosen.model_id}</code>{chosen.kind ? ` (${chosen.kind})` : ''}. </> : null}
            {per ? <>{t('Measured about {time} per tile on this computer.', { time: fmtPerTile(per.secondsPerTile) })} </> : null}
            {chosen ? <Link to={`/model/${encodeURIComponent(chosen.model_id)}`}>{t('Model card')}</Link> : null}
          </>
        }
      >
        {({ id, describedBy }) => (
          <select
            id={id}
            className="ui-select"
            aria-describedby={describedBy}
            value={value ?? ''}
            disabled={models.isPending}
            onChange={(e) => onChange(e.target.value === '' || e.target.value === def?.model_id ? undefined : e.target.value)}
          >
            <option value="">{def ? `${def.model_id} (${t('default')})` : t('Service default')}</option>
            {eff.filter((m) => m.model_id !== def?.model_id).map((m) => (
              <option key={m.model_id} value={m.model_id} disabled={!m.serving}>
                {m.model_id}{m.serving ? '' : ` — ${t('not serving')}`}
              </option>
            ))}
          </select>
        )}
      </Field>
      {notServing.length > 0 && (
        /* UI review V-5: the reasons used to sit in the middle of the flow. Collapsed, but still in the page and in
           the accessibility tree; the disabled options above keep saying "not serving". */
        <details className="muted model-select__reasons" data-testid="model-not-serving">
          <summary>{notServing.length === 1 ? t('One model cannot be chosen') : t('{n} models cannot be chosen', { n: notServing.length })}</summary>
          <ul>
            {notServing.map((m) => <li key={m.model_id}><code>{m.model_id}</code> {t('cannot be chosen:')} {m.not_serving_reason ?? t('not serving')}.</li>)}
          </ul>
        </details>
      )}
    </div>
  );
}

/**
 * Confirmation before a slow model starts: "≈ N tiles × M s ≈ T". `run(go)` calls `go` at once when the model is fast
 * or not yet measured, otherwise after the user confirms.
 */
export function useSlowModelConfirm(model: ModelSummary | undefined) {
  const [pending, setPending] = useState<{ est: Estimate; go: () => void } | null>(null);
  const t = useT();
  function run(tiles: number, go: () => void) {
    const est = estimate(model, tiles);
    if (est && est.totalSeconds > SLOW_SECONDS) setPending({ est, go });
    else go();
  }
  const dialog = (
    <Dialog
      open={pending !== null}
      title={t('This model is slow')}
      onClose={() => setPending(null)}
      actions={
        <>
          <Button onClick={() => setPending(null)}>{t('Cancel')}</Button>
          <Button variant="primary" onClick={() => { const p = pending; setPending(null); p?.go(); }}>{t('Start anyway')}</Button>
        </>
      }
    >
      {pending && (
        <p data-testid="slow-model-estimate">
          <code>{model?.model_id}</code>: {describeEstimate(pending.est)}.{' '}
          {t('The time is the mean of the last tiles this service scored on this computer; it is an estimate, not a guarantee.')}
        </p>
      )}
    </Dialog>
  );
  return { run, dialog };
}
