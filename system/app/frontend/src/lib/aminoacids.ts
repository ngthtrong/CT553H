import { msg } from '../i18n';

/**
 * Side-chain class of each amino acid, for the one-line "what changes" summary in the cell details (30 Nov 2026).
 * A textbook grouping, shown as context for reading a substitution; the model does not use it and it is not a
 * prediction.
 */
const CLASS: Record<string, string> = {
  A: msg('hydrophobic'), V: msg('hydrophobic'), L: msg('hydrophobic'), I: msg('hydrophobic'), M: msg('hydrophobic'),
  F: msg('aromatic'), W: msg('aromatic'), Y: msg('aromatic'),
  S: msg('polar'), T: msg('polar'), N: msg('polar'), Q: msg('polar'),
  K: msg('positive'), R: msg('positive'), H: msg('positive'),
  D: msg('negative'), E: msg('negative'),
  G: msg('glycine'), P: msg('proline'), C: msg('cysteine'),
};

export function aaClass(aa: string): string | null {
  return CLASS[aa.toUpperCase()] ?? null;
}
