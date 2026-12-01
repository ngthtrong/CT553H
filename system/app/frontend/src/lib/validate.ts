import { AMINO_ACIDS, TILE_LENGTH } from '../api/types';
import { getLang, translate } from '../i18n';

export interface SequenceIssue {
  kind: 'length' | 'character';
  message: string;
  /** 1-based position of the first offending character (character issues only). */
  position?: number;
}

export interface SequenceCheck {
  /** Trimmed and upper-cased, as the server will do it. */
  value: string;
  /** Indices (0-based) of characters that are not standard amino acids. */
  badIndices: number[];
  issue: SequenceIssue | null;
}

function describeChar(ch: string): string {
  const t = (s: string) => translate(getLang(), s);
  if (ch === ' ' || ch === '\t' || ch === '\n') return t('a space or line break');
  if (ch === '*') return t("'*' (a stop symbol)");
  return `'${ch}'`;
}

/**
 * Upper-case ASCII letters only. `toUpperCase()` turns `ı` into `I`, `ſ` into `S` and `ß` into `SS`, so a mistyped
 * character would look like a valid amino acid here and then be refused by the server (PROP-02, 29 Nov 2026).
 */
export function asciiUpper(text: string): string {
  return Array.from(text, (ch) => (ch.charCodeAt(0) < 128 ? ch.toUpperCase() : ch)).join('');
}

/** Client-side check of a typed tile. Mirrors the server rules of api-spec §3 step 4. */
export function checkSequence(raw: string): SequenceCheck {
  const value = asciiUpper(raw.trim());
  const t = (s: string, vars?: Record<string, string | number>) => translate(getLang(), s, vars);
  const badIndices: number[] = [];
  for (let i = 0; i < value.length; i += 1) {
    if (!AMINO_ACIDS.includes(value.charAt(i))) badIndices.push(i);
  }
  if (badIndices.length > 0) {
    const first = badIndices[0] ?? 0;
    return {
      value,
      badIndices,
      issue: {
        kind: 'character',
        position: first + 1,
        message:
          badIndices.length === 1
            ? t('Position {pos}: {char} is not a standard amino acid.', { pos: first + 1, char: describeChar(value.charAt(first)) })
            : t('Position {pos}: {char} is not a standard amino acid ({n} characters are not standard).',
              { pos: first + 1, char: describeChar(value.charAt(first)), n: badIndices.length }),
      },
    };
  }
  if (value.length !== TILE_LENGTH) {
    return {
      value,
      badIndices,
      issue: {
        kind: 'length',
        message: t('The sequence must have exactly {len} amino acids; it has {n}.', { len: TILE_LENGTH, n: value.length }),
      },
    };
  }
  return { value, badIndices, issue: null };
}
