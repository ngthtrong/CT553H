import { useId } from 'react';
import { prettyEvent } from '../lib/labels';
import { useT } from '../i18n';

export type ScaleMode = 'prob' | 'raw' | 'spread';

/** `spread` (plan-system 1.3) is offered only when every cell carries the seed spread of an ensemble model. */
export function ScaleToggle({ mode, onChange, eventDefinition: rawEvent, hasSpread = false }: { mode: ScaleMode; onChange: (m: ScaleMode) => void; eventDefinition: string; hasSpread?: boolean }) {
  const eventDefinition = prettyEvent(rawEvent);
  const t = useT();
  const name = useId();
  return (
    <fieldset className="row" style={{ border: 0, padding: 0, margin: 0 }}>
      <legend className="visually-hidden">{t('Quantity shown in the heatmap')}</legend>
      <span className="matrix-toolbar__label" aria-hidden="true">{t('View')}</span>
      <label>
        <input type="radio" name={name} checked={mode === 'prob'} onChange={() => onChange('prob')} /> {t('Probability')} {eventDefinition}
      </label>
      <label>
        <input type="radio" name={name} checked={mode === 'raw'} onChange={() => onChange('raw')} /> {t('Raw score')}
      </label>
      {hasSpread && (
        <label>
          <input type="radio" name={name} checked={mode === 'spread'} onChange={() => onChange('spread')} /> {t('Seed spread')}
        </label>
      )}
    </fieldset>
  );
}
