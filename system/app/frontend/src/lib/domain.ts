import type { DomainStatus, PredictionResult, Warning } from '../api/types';
import { getLang, msg, translate } from '../i18n';

export interface StatusPresentation {
  label: string;
  /** One of four fill patterns (ui-design §3.2) so that colour is never the only carrier. */
  pattern: 'solid' | 'hatched' | 'dotted' | 'empty';
  predicted: boolean;
  /** Whether scores need an amber warning before the heatmap (rule W-2). */
  needsWarning: boolean;
}

export const STATUS: Record<DomainStatus, StatusPresentation> = {
  measured_in_domain: { label: msg('In domain (measured)'), pattern: 'solid', predicted: false, needsWarning: false },
  measured_out_of_domain: { label: msg('Outside the domain (measured)'), pattern: 'hatched', predicted: false, needsWarning: false },
  measured_unreliable: { label: msg('Unreliable measurement'), pattern: 'dotted', predicted: false, needsWarning: true },
  // R3 gate: between the in/out cuts. Dotted like other uncertain states; the label tells them apart (W-2).
  measured_borderline: { label: msg('Borderline (measured)'), pattern: 'dotted', predicted: false, needsWarning: true },
  predicted_in_domain: { label: msg('In domain (predicted)'), pattern: 'solid', predicted: true, needsWarning: true },
  predicted_out_of_domain: { label: msg('Outside the domain (predicted)'), pattern: 'hatched', predicted: true, needsWarning: true },
  predicted_borderline: { label: msg('Borderline (predicted)'), pattern: 'dotted', predicted: true, needsWarning: true },
  unknown: { label: msg('Domain unknown'), pattern: 'empty', predicted: false, needsWarning: true },
};

const FALLBACK_TEXT: Partial<Record<DomainStatus, { code: Warning['code']; message: string }>> = {
  unknown: {
    code: 'DOMAIN_UNKNOWN',
    message: msg('The domain of this tile is unknown. The model was trained only on tiles that behave as degrons (wild-type PSI ≤ 4.0) and cannot check this one.'),
  },
  measured_unreliable: {
    code: 'DOMAIN_UNRELIABLE',
    message: msg('The measurement of this tile rests on too few reads; whether it is in the domain is uncertain.'),
  },
  measured_borderline: {
    code: 'DOMAIN_BORDERLINE',
    message: msg('This tile lies between the in-domain and out-of-domain cuts of the domain gate; the scores may not apply to it.'),
  },
  predicted_borderline: {
    code: 'DOMAIN_BORDERLINE',
    message: msg('The predicted domain status of this tile lies between the in-domain and out-of-domain cuts; the scores may not apply to it.'),
  },
  predicted_in_domain: {
    code: 'PREDICTED_DOMAIN',
    message: msg('The domain status of this tile is predicted, not measured.'),
  },
  predicted_out_of_domain: {
    code: 'PREDICTED_DOMAIN',
    message: msg('The domain status of this tile is predicted, not measured.'),
  },
};

/**
 * Warnings to show above the heatmap. The server list is authoritative; if the server omitted the
 * warning that its own domain status requires (rule W-2), the client adds it rather than showing
 * scores without it.
 */
export function effectiveWarnings(result: PredictionResult): Warning[] {
  const out = [...result.warnings];
  const fb = FALLBACK_TEXT[result.domain.status];
  if (fb && !out.some((w) => w.code === fb.code)) out.push({ code: fb.code, message: fb.message });
  return out;
}

export function isOverridden(result: PredictionResult): boolean {
  return result.warnings.some((w) => w.code === 'OUT_OF_DOMAIN_OVERRIDDEN');
}

/**
 * The interface never shows a score without the domain status and the model version
 * (ui-design principle 1). Returns the reason when a response cannot be shown.
 */
export function unshowableReason(result: Partial<PredictionResult> | null | undefined): string | null {
  if (!result) return msg('The response was empty.');
  if (!result.domain?.status) return msg('The response has no domain status.');
  if (!result.provenance?.model_id) return msg('The response has no model version.');
  if (!result.provenance.evidence_label || !result.provenance.event_definition) {
    return msg('The response does not say what the numbers mean.');
  }
  if (!Array.isArray(result.cells) || result.cells.length === 0) return msg('The response has no scores.');
  return null;
}

/**
 * The domain message in the interface language (plan-system 5.3). In English the server's own sentence is shown as
 * sent. In another language it is rebuilt from the status, the measured PSI and the gate, following the templates of
 * `domain_message` in backend/degron_footprint/prediction.py, because those sentences carry numbers and cannot be
 * looked up whole. A status this function does not know keeps the server's sentence.
 */
export function domainMessage(domain: { status: DomainStatus; message: string; psi_wt_measured?: number | null; gate_model_id?: string | null }): string {
  const lang = getLang();
  if (lang === 'en') return domain.message;
  const psi = typeof domain.psi_wt_measured === 'number' ? domain.psi_wt_measured.toFixed(2) : '';
  const gate = domain.gate_model_id ?? 'R3';
  const t = (s: string) => translate(lang, s, { psi, gate });
  switch (domain.status) {
    case 'measured_in_domain': return t(msg('Tile PSI measured in the GPS peptidome screen (replicate 1).'));
    case 'measured_out_of_domain': return t(msg('Screen PSI {psi} (GPS peptidome, replicate 1) maps to P(in domain) < 0.5 under gate {gate}: outside the training domain.'));
    case 'measured_borderline': return t(msg('Screen PSI {psi} (GPS peptidome, replicate 1) maps to 0.5 <= P(in domain) < 0.8 under gate {gate}: borderline.'));
    case 'measured_unreliable': return t(msg('The tile is in the GPS peptidome screen, but too few reads or no PSI: the measurement is unreliable.'));
    case 'predicted_in_domain':
    case 'predicted_out_of_domain':
    case 'predicted_borderline': return t(msg('Domain predicted by gate model {gate}; not measured.'));
    case 'unknown': return t(msg('Domain unknown: no measurement and no gate model for this tile.'));
    default: return domain.message;
  }
}
