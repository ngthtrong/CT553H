import { useT } from '../i18n';
import { SourceNote } from './SourceNote';


export interface LayerState {
  measured: boolean;
  clinvar: boolean;
  /** plan-system 2.4: curated UniProt sequence features (modified residue, cross-link, region, motif, …). */
  features: boolean;
}

interface Props {
  state: LayerState;
  onChange: (s: LayerState) => void;
  /** Reason the layers cannot be offered, or null when they can. A disabled control explains itself (ui-design §3.3). */
  unavailableReason: string | null;
  clinvarAttribution: string;
  clinvarDisclaimer: string;
  /** Attribution of the UniProt feature source, beside its own toggle (rule W-6). */
  featureAttribution: string;
  /** One short line per source; the full wording above is behind "?" (30 Nov 2026). */
  clinvarShort: string;
  featureShort: string;
  /** The limit of the measured layer, while it is on and has values; null otherwise. */
  measuredShort?: string | null;
}

export function LayerToggles({
  state, onChange, unavailableReason, clinvarAttribution, clinvarDisclaimer, featureAttribution, clinvarShort, featureShort, measuredShort,
}: Props) {
  const off = unavailableReason !== null;
  const t = useT();
  return (
    <fieldset style={{ border: 0, padding: 0, margin: 0 }}>
      <legend className="visually-hidden">{t('Overlay layers')}</legend>
      <div className="row">
        <span className="matrix-toolbar__label" aria-hidden="true">{t('Layers')}</span>
        <label>
          <input
            type="checkbox"
            checked={state.measured}
            disabled={off}
            onChange={(e) => onChange({ ...state, measured: e.target.checked })}
          />{' '}
          {t('Measured ΔPSI')}
        </label>
        <label>
          <input
            type="checkbox"
            checked={state.clinvar}
            disabled={off}
            onChange={(e) => onChange({ ...state, clinvar: e.target.checked })}
          />{' '}
          {t('ClinVar variants')}
        </label>
        <label>
          <input
            type="checkbox"
            checked={state.features}
            disabled={off}
            onChange={(e) => onChange({ ...state, features: e.target.checked })}
          />{' '}
          {t('UniProt features')}
        </label>
      </div>
      {off && <p className="muted" style={{ margin: '0.25rem 0' }}>{t('Layers are unavailable:')} {t(unavailableReason ?? '')}</p>}
      {/* 5.3: the attribution and disclaimer are the data provider's own words and stay as they are written, in
          every language. 29 Nov 2026: the attribution of a layer shows beside the toggles while that layer is on (W-6), instead of
          both sources being printed whether or not anything from them is drawn. The cell details repeat it when
          they name a ClinVar variant or a UniProt feature, and every export carries it. */}
      {(state.clinvar || state.features || measuredShort) && (
        <p className="muted layer-sources" data-testid="layer-sources" style={{ margin: '0.25rem 0', display: 'flex', flexWrap: 'wrap', gap: '0.25rem 1.25rem' }}>
          {measuredShort && <span data-testid="measured-notice">{measuredShort}</span>}
          {state.clinvar && <SourceNote testId="clinvar-notice" short={clinvarShort} full={`${clinvarAttribution} ${clinvarDisclaimer}`} />}
          {state.features && <SourceNote testId="feature-notice" short={featureShort} full={featureAttribution} />}
        </p>
      )}
    </fieldset>
  );
}
