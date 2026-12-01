/**
 * Display-only wording of the scientific labels (UI review V-4, 22 Nov 2026).
 *
 * The backend stores `P(DeltaPSI >= 1.0)` and `development OOF benchmark, not external validation`, and those exact
 * strings go into snapshots, exports and the provenance of every saved analysis (plan-system A-6, B-5). They are
 * never rewritten there: reopening an old snapshot must give the same text it was saved with. Only what the
 * interface shows is rewritten, and only into typography and a spelled-out abbreviation — the meaning, the strength
 * of the claim and the order "label before number" (R-1) are unchanged.
 */

/** `P(DeltaPSI >= 1.0)` -> `P(ΔPSI ≥ 1)`. Leaves anything it does not recognise alone. */
export function prettyEvent(s: string): string {
  return s
    .replace(/DeltaPSI/g, 'ΔPSI')
    .replace(/>=/g, '≥')
    .replace(/<=/g, '≤')
    .replace(/(≥|≤)\s*(\d+)\.0\b/g, '$1 $2');
}

/** `development OOF benchmark…` -> `development out-of-fold benchmark…`; same claim, no abbreviation. */
export function prettyEvidence(s: string): string {
  return s.replace(/\bOOF\b/g, 'out-of-fold');
}

/**
 * The evidence label without its parenthetical detail, for the one line before the numbers (29 Nov 2026):
 * `development benchmark (post-hoc transfer, previously examined held-out source), not external validation` ->
 * `development benchmark, not external validation`. The claim and its limit ("not external validation") stay; the
 * detail is folded behind "?" beside it, and snapshots/exports keep the stored string.
 */
export function shortEvidence(s: string): string {
  return prettyEvidence(s).replace(/\s*\([^)]*\)/g, '').replace(/\s+,/g, ',').trim();
}
