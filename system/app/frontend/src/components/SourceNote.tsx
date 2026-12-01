import { Explain } from './Explain';

/**
 * A data provider's credit in one short line, with the provider's own full wording behind "?" (30 Nov 2026).
 *
 * Rule W-6 asks for the attribution beside the layer toggle while the layer is on; the short line names the source
 * and, for ClinVar, the duty that matters at a glance ("not for diagnosis"). The full attribution and disclaimer
 * stay in the DOM, in the provenance block and in every export, unchanged and untranslated.
 */
export function SourceNote({ short, full, testId }: { short: string; full: string; testId?: string }) {
  return (
    <span className="source-note" data-testid={testId}>
      <Explain label={short}>{full}</Explain>
    </span>
  );
}
