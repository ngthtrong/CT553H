import type { ApiError } from '../api/errors';
import { useT } from '../i18n';
import { serverText } from '../lib/serverText';

/** The refused-out-of-domain page of ui-design §3.4. */
export function RefusalNotice({ error, onOverride, onBack }: { error: ApiError; onOverride: () => void; onBack: () => void }) {
  const t = useT();
  return (
    <section className="card" aria-labelledby="refusal-heading" data-testid="refusal">
      <h2 id="refusal-heading" style={{ marginTop: 0 }}>{t('This tile is outside the domain of the model')}</h2>
      <div className="banner warn" role="alert">
        <span className="label">{t('Not scored')}</span>{' '}
        {serverText(error.message)}
      </div>
      <p>
        {t('The model was trained only on tiles that behave as degrons, so a score for such a tile would not be meaningful.')}
      </p>
      <div className="row">
        <button type="button" className="primary" onClick={onBack}>
          {t('Choose another tile')}
        </button>
        <button type="button" onClick={onOverride}>
          {t('Score anyway')}
        </button>
      </div>
    </section>
  );
}
