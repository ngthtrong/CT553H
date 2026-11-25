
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
}

export function LayerToggles({
  state, onChange, unavailableReason, clinvarAttribution, clinvarDisclaimer, featureAttribution,
}: Props) {
  const off = unavailableReason !== null;
  return (
    <fieldset style={{ border: 0, padding: 0, margin: 0 }}>
      <legend className="visually-hidden">Overlay layers</legend>
      <div className="row">
        <span className="matrix-toolbar__label" aria-hidden="true">Layers</span>
        <label>
          <input
            type="checkbox"
            checked={state.measured}
            disabled={off}
            onChange={(e) => onChange({ ...state, measured: e.target.checked })}
          />{' '}
          Measured ΔPSI
        </label>
        <label>
          <input
            type="checkbox"
            checked={state.clinvar}
            disabled={off}
            onChange={(e) => onChange({ ...state, clinvar: e.target.checked })}
          />{' '}
          ClinVar variants
        </label>
        <label>
          <input
            type="checkbox"
            checked={state.features}
            disabled={off}
            onChange={(e) => onChange({ ...state, features: e.target.checked })}
          />{' '}
          UniProt features
        </label>
      </div>
      {off && <p className="muted" style={{ margin: '0.25rem 0' }}>Layers are unavailable: {unavailableReason}</p>}
      {/* 10.6: one line instead of two. Rule W-6 asks for the attribution beside the toggle and before it is used,
          which this still is; the ClinVar disclaimer keeps its own sentence because it is a duty, not a credit. */}
      <p className="muted" data-testid="layer-sources" style={{ margin: '0.25rem 0' }}>
        <span data-testid="clinvar-notice">{clinvarAttribution} {clinvarDisclaimer}</span>{' '}
        <span data-testid="feature-notice">{featureAttribution}</span>
      </p>
    </fieldset>
  );
}
