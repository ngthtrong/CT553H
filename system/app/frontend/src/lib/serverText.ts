/**
 * Vietnamese for the English sentences and codes the API sends to the screen.
 *
 * The API keeps answering in English: stored records, snapshots and exports must not depend on the reader's language.
 * Only what is displayed goes through here. A sentence this file does not know stays as it came, never empty.
 */
import { msg, tx } from '../i18n';

/** Sentences the API sends verbatim. Listed so that `tests/i18n.test.ts` asks for a Vietnamese entry for each. */
export const SERVER_SENTENCES = [
  msg('Each tile is scored independently in its own 28-residue context; this is not a phenotype of the whole protein. Overlapping windows are shown separately and never averaged.'),
  msg('Descriptive comparison of two models (or two runs) on the same tile; it does not tell which model is right. Development benchmark, not external validation.'),
  msg('Retrospective priority list, development benchmark; not an experimentally validated design. It ranks substitutions of this tile only and is never used to update the model.'),
  msg('A worse agreement may come from another assay, conditions, replicate handling or tiles; it does not by itself mean that the model is wrong. Nothing is changed automatically.'),
  msg('A loaded snapshot does not change what this instance serves until it is activated with the ETL, and activating one never changes a saved analysis: each keeps the ClinVar overlay stored with it.'),
  msg('The tile was scored outside the training domain (override); no candidate is proposed unless include_out_of_domain is set.'),
  msg('The dataset endpoint is not declared comparable with GPS ΔPSI; observations are shown in their own units and no pooled residual or metric is computed.'),
  msg('No observation matches the analysed sequence, position and mutant.'),
  msg('Spearman needs at least three pairs and values that are not all equal.'),
  msg('If this address can be used, a message with a link is on its way. Check your inbox.'),
  msg('If this address has an account, it has an invitation to accept after signing in.'),
];

/** Sentences that carry numbers: the pattern finds them, the template is the key of the translation. */
const PATTERNS: { re: RegExp; template: string; vars: (m: RegExpExecArray) => Record<string, string> }[] = [
  {
    re: /^The domain gate places this tile outside the training domain: its measured screen PSI( \([\d.]+\))? maps to P\(in domain\) < 0\.5\. Use "Score anyway" to score it regardless \(API clients: send override_domain true\)\.$/,
    template: msg('The domain gate places this tile outside the training domain: its measured screen PSI{psi} maps to P(in domain) < 0.5. Use "Score anyway" to score it regardless (API clients: send override_domain true).'),
    vars: (m) => ({ psi: m[1] ?? '' }),
  },
  {
    re: /^The domain gate places this tile outside the training domain: its predicted screen PSI( \([\d.]+\))? maps to P\(in domain\) < 0\.5\. Use "Score anyway" to score it regardless \(API clients: send override_domain true\)\.$/,
    template: msg('The domain gate places this tile outside the training domain: its predicted screen PSI{psi} maps to P(in domain) < 0.5. Use "Score anyway" to score it regardless (API clients: send override_domain true).'),
    vars: (m) => ({ psi: m[1] ?? '' }),
  },
  {
    re: /^top 10 % \(rank (\d+)\) with seed SD ([\d.]+) ≥ ([\d.]+) \(75th percentile of the tile\)$/,
    template: msg('top 10 % (rank {rank}) with seed SD {sd} ≥ {cut} (75th percentile of the tile)'),
    vars: (m) => ({ rank: m[1]!, sd: m[2]!, cut: m[3]! }),
  },
  {
    re: /^P differs by ([+-][\d.]+) between the two analyses \(threshold ([\d.]+)\)$/,
    template: msg('P differs by {d} between the two analyses (threshold {cut})'),
    vars: (m) => ({ d: m[1]!, cut: m[2]! }),
  },
  {
    re: /^ClinVar variant\(s\) at this residue: (.+) \(not a diagnosis\)$/,
    template: msg('ClinVar variant(s) at this residue: {list} (not a diagnosis)'),
    vars: (m) => ({ list: m[1]! }),
  },
];

export function serverText(text: string): string {
  for (const p of PATTERNS) {
    const m = p.re.exec(text);
    if (m) return tx(p.template, p.vars(m));
  }
  return tx(text);
}

const WARNING_SHORT: Record<string, string> = {
  TRAINING_PEPTIDE: msg('training peptide'),
  DOMAIN_UNRELIABLE: msg('domain unreliable'),
  DOMAIN_BORDERLINE: msg('domain borderline'),
  DOMAIN_UNKNOWN: msg('domain unknown'),
  PREDICTED_DOMAIN: msg('predicted domain'),
  OUT_OF_DOMAIN_OVERRIDDEN: msg('out of domain overridden'),
};

/** A warning code as a short label for a table cell; the full warning sentence is shown on the result itself. */
export const warningLabel = (code: string): string => tx(WARNING_SHORT[code] ?? code.replaceAll('_', ' ').toLowerCase());

const COUNT_LABEL: Record<string, string> = {
  rows: msg('rows'),
  valid: msg('valid'),
  missing: msg('missing'),
  duplicate: msg('duplicate'),
  conflicting: msg('conflicting'),
  rejected: msg('rejected'),
  warnings: msg('warnings'),
  mapping_verified: msg('mapping verified'),
  mapping_unverified: msg('mapping unverified'),
  observations: msg('observations'),
  selected: msg('selected'),
  unmatched_sequence: msg('unmatched sequence'),
  missing_value: msg('missing value'),
  mapping_conflict: msg('mapping conflict'),
  other_replicates: msg('other replicates'),
};

/** A counter name of an import or comparison report. */
export const countLabel = (key: string): string => tx(COUNT_LABEL[key] ?? key.replaceAll('_', ' '));
