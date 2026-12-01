import type { DomainInfo, Provenance, Warning } from '../api/types';
import { STATUS, domainMessage } from '../lib/domain';
import { fmtPsi } from '../lib/format';
import { prettyEvent, prettyEvidence, shortEvidence } from '../lib/labels';
import { Explain } from './Explain';
import { useT } from '../i18n';

const GLYPH = { solid: '●', hatched: '▨', dotted: '◌', empty: '○' } as const;

/** Statuses whose `message` only restates the warning below it (no PSI value in it): then it is not printed twice. */
const MESSAGE_IS_REDUNDANT: Partial<Record<string, Warning['code']>> = {
  measured_unreliable: 'DOMAIN_UNRELIABLE',
  unknown: 'DOMAIN_UNKNOWN',
};

/**
 * One strip before the numbers (UI review V-3, 22 Nov 2026) in place of the three to five separate banners that all
 * carried the same left border and the same weight. The order of the rules is unchanged and so is the reading order:
 *
 *  - row 1, strongest: the domain status in words, with the measured PSI when there is one (W-1);
 *  - row 2: the out-of-domain override, in danger colours, when the user asked for scores anyway (W-3);
 *  - row 3: the amber warnings, as one block, not dismissible (W-2, W-7);
 *  - row 4, quietest: what kind of evidence the numbers are and which event they estimate (W-5, W-4).
 *
 * Everything here precedes the scores in the DOM (R-1). The full record stays in the provenance footer (FR-14); this
 * strip does not repeat the hashes, versions or disclaimers that live there.
 */
export function EvidenceStrip({ domain, warnings, overridden, provenance, announce = true }:
{ domain: DomainInfo; warnings: Warning[]; overridden: boolean; provenance: Provenance; announce?: boolean }) {
  const s = STATUS[domain.status];
  const t = useT();
  const measured = domain.psi_wt_measured !== null && domain.psi_wt_measured !== undefined;
  const rest = warnings.filter((w) => w.code !== 'OUT_OF_DOMAIN_OVERRIDDEN');
  const redundant = MESSAGE_IS_REDUNDANT[domain.status];
  const showMessage = !(redundant && rest.some((w) => w.code === redundant));
  const level = overridden || domain.status.endsWith('_out_of_domain') ? 'danger' : rest.length ? 'warn' : 'ok';
  const role = announce ? 'alert' : 'note';

  return (
    <section
      className="evidence-strip"
      data-testid="evidence-strip"
      data-level={level}
      aria-labelledby="domain-heading"
    >
      <div className="evidence-strip__head" data-testid="domain-banner" data-status={domain.status}>
        <h2 id="domain-heading">
          <span aria-hidden="true">{GLYPH[s.pattern]} </span>
          {t('Domain:')} {t(s.label)}
          {measured && <> — {t('measured tile PSI {psi}', { psi: fmtPsi(domain.psi_wt_measured) })}</>}
        </h2>
        {/* 29 Nov 2026: in domain, the status says it all and its source folds behind "?"; any other status keeps its
            message in the open, because there the message is the reason the numbers need care. */}
        {showMessage && level !== 'ok' && <p>{domainMessage(domain)}</p>}
        {showMessage && level === 'ok' && domain.message && (
          <p className="evidence-strip__source"><Explain testId="domain-explain" label={t('Source of the domain status')}>{domainMessage(domain)}</Explain></p>
        )}
      </div>

      {overridden && (
        <p className="evidence-strip__row evidence-strip__row--danger" role={role} data-testid="override-banner">
          <span className="label">{t('Override')}</span>{' '}
          {t('Out-of-domain override: this tile is measured to be outside the domain of the model, and you chose to score it. The numbers below are not meaningful for this tile. This warning is part of every export.')}
        </p>
      )}

      {rest.length > 0 && (
        <div className="evidence-strip__row evidence-strip__row--warn" role={role} data-testid="warning-list">
          <span className="label">{t('Warning')}</span>{' '}
          {rest.length === 1 ? (
            t(rest[0]?.message ?? '')
          ) : (
            <ul>
              {rest.map((w) => (
                <li key={w.code}>{t(w.message)}</li>
              ))}
            </ul>
          )}
        </div>
      )}

      <p className="evidence-strip__row evidence-strip__row--quiet" data-testid="evidence-label">
        <strong>{t('Evidence:')}</strong>{' '}
        {/* The stored label is never rewritten (snapshots, exports); only what is shown is translated, for the labels
            the tables know. An unknown label is shown as stored. */}
        {shortEvidence(provenance.evidence_label) === prettyEvidence(provenance.evidence_label)
          ? t(prettyEvidence(provenance.evidence_label))
          : <Explain testId="evidence-explain" label={t(shortEvidence(provenance.evidence_label))}>{t(prettyEvidence(provenance.evidence_label))}.</Explain>}
        . <strong>{t('Event:')}</strong>{' '}
        {prettyEvent(provenance.event_definition)}.
      </p>
    </section>
  );
}
