import type { Provenance } from '../api/types';
import { fmtDateTime } from '../lib/format';
import { prettyEvent, prettyEvidence } from '../lib/labels';
import { useT } from '../i18n';

/**
 * Provenance (FR-14). Since 29 Nov 2026 one line stays visible — model, time and the disclaimers, the "always visible
 * provenance line" of ui-design §200 — and the full record (hashes, versions, data sources) folds into a native
 * `<details>`. Nothing is removed: the folded record is still in the document and in every export.
 */
export function ProvenanceFooter({ provenance: p, clinvarFileDate }: { provenance: Provenance; clinvarFileDate?: string | null }) {
  const t = useT();
  return (
    <footer className="provenance" aria-label={t('Provenance of this result')} data-testid="provenance">
      <p className="provenance__line" data-testid="provenance-line">
        <strong>{t('Provenance')}</strong>{' '}
        {t('Model')} <code>{p.model_id}</code> · {t('generated {time}', { time: fmtDateTime(p.generated_at) })}.{' '}
        {p.disclaimers.map((d) => t(d)).join(' ')}
      </p>
      <details className="provenance__details">
        <summary>{t('Full provenance')}</summary>
      <dl>
        <dt>{t('Model')}</dt>
        <dd>
          <code>{p.model_id}</code>
          {p.model_kind ? ` (${p.model_kind})` : ''}
        </dd>
        <dt>{t('Weights SHA-256')}</dt>
        <dd>
          <code>{p.weights_sha256}</code>
        </dd>
        {p.feature_spec && (
          <>
            <dt>{t('Features')}</dt>
            <dd>{p.feature_spec}</dd>
          </>
        )}
        <dt>{t('Event')}</dt>
        <dd>{prettyEvent(p.event_definition)}</dd>
        <dt>{t('Evidence')}</dt>
        <dd>{prettyEvidence(p.evidence_label)}</dd>
        <dt>{t('Domain')}</dt>
        <dd>{p.domain_description}</dd>
        <dt>{t('Data sources')}</dt>
        <dd>
          {p.data_sources.map((s) => `${s.name} (${s.version}; ${s.license_name})`).join('; ') || t('none listed')}
        </dd>
        {clinvarFileDate && (
          <>
            <dt>{t('ClinVar file')}</dt>
            <dd>{t('dated {date}', { date: clinvarFileDate })}</dd>
          </>
        )}
        <dt>{t('Code version')}</dt>
        <dd>{p.code_version}</dd>
        <dt>{t('Generated')}</dt>
        <dd>{fmtDateTime(p.generated_at)}</dd>
      </dl>
      </details>
    </footer>
  );
}
