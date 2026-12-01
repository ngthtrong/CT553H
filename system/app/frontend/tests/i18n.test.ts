/**
 * UX-07 / UX-08 (plan-system 5.3): the Vietnamese tables cover every sentence the code asks to translate.
 *
 * The source is scanned for the literals passed to `t(…)`, `translate(…, …)` and `msg(…)` — including both branches of
 * a conditional inside the call — and each must have a Vietnamese entry. A sentence without one would show in
 * English in a Vietnamese page; this test names it instead of letting it slip through.
 */
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { VI, VI_TABLES } from '../src/i18n/vi';
import { translate } from '../src/i18n';

const SRC = join(__dirname, '..', 'src');

function files(dir: string): string[] {
  return readdirSync(dir).flatMap((f) => {
    const p = join(dir, f);
    return statSync(p).isDirectory() ? files(p) : /\.(ts|tsx)$/.test(f) && !/schema\.d\.ts$/.test(f) ? [p] : [];
  });
}

/** String literals among the first argument of each call to t(), msg() or translate(lang, …). */
export function keysIn(code: string): string[] {
  const keys: string[] = [];
  const call = /\b(?:t|tr|tx|msg)\(|\btranslate\([^,()]+(?:\(\))?,\s*/g;
  let m: RegExpExecArray | null;
  while ((m = call.exec(code)) !== null) {
    let i = m.index + m[0].length;
    let depth = 0;
    while (i < code.length) {
      const ch = code[i]!;
      if (ch === "'" || ch === '"' || ch === '`') {
        let j = i + 1;
        let lit = '';
        while (j < code.length && code[j] !== ch) {
          if (code[j] === '\\') { lit += code[j + 1]; j += 2; continue; }
          lit += code[j]; j += 1;
        }
        if (ch !== '`' || !lit.includes('${')) keys.push(lit);
        i = j + 1;
        continue;
      }
      if (ch === '(' || ch === '{' || ch === '[') depth += 1;
      else if (ch === ')' || ch === '}' || ch === ']') { if (depth === 0) break; depth -= 1; }
      else if (ch === ',' && depth === 0) break;
      i += 1;
    }
  }
  return keys.filter((k) => /[A-Za-z]/.test(k));
}

describe('UX-07 every translatable sentence has a Vietnamese entry', () => {
  const found = new Map<string, string>();
  // comments may quote a call as an example; only code counts
  const code = (f: string) => readFileSync(f, 'utf8').replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '');
  for (const f of files(SRC)) for (const k of keysIn(code(f))) if (!found.has(k)) found.set(k, f.replace(SRC, 'src'));

  it('finds the calls (the scanner itself works)', () => {
    expect(found.size).toBeGreaterThan(50);
    expect(keysIn("t(n === 1 ? 'one' : 'many', { n })")).toEqual(['one', 'many']);
    expect(keysIn("translate(getLang(), 'x y')")).toEqual(['x y']);
  });

  it('no sentence is missing from the Vietnamese tables', () => {
    const missing = [...found].filter(([k]) => !(k in VI)).map(([k, f]) => `${f}: ${k}`);
    expect(missing).toEqual([]);
  });

  it('two tables never give one English sentence different translations', () => {
    const seen = new Map<string, string>();
    const conflicts: string[] = [];
    for (const [name, table] of Object.entries(VI_TABLES)) {
      for (const [k, v] of Object.entries(table)) {
        if (seen.has(k) && seen.get(k) !== v) conflicts.push(`${name}: ${k}`);
        seen.set(k, v);
      }
    }
    expect(conflicts).toEqual([]);
  });

  it('every placeholder of an English sentence is kept in its translation', () => {
    const bad = Object.entries(VI).filter(([k, v]) => {
      const names = (s: string) => [...s.matchAll(/\{(\w+)\}/g)].map((x) => x[1]).sort().join(',');
      return names(k) !== names(v);
    }).map(([k]) => k);
    expect(bad).toEqual([]);
  });

  it('UX-08 every warning the server can send has a Vietnamese text', () => {
    // WARNING_TEXT of backend/degron_footprint/prediction.py: implicit concatenation of adjacent literals per key
    const py = readFileSync(join(__dirname, '..', '..', 'backend', 'degron_footprint', 'prediction.py'), 'utf8');
    const block = py.slice(py.indexOf('WARNING_TEXT = {'), py.indexOf('}', py.indexOf('WARNING_TEXT = {')));
    const texts = [...block.matchAll(/'[A-Z_]+':((?:\s*'(?:[^'\\]|\\.)*')+)/g)].map((m) => [...m[1]!.matchAll(/'((?:[^'\\]|\\.)*)'/g)].map((x) => x[1]).join(''));
    expect(texts.length).toBeGreaterThanOrEqual(7);
    expect(texts.filter((x) => !(x in VI))).toEqual([]);
  });

  it('falls back to English and fills placeholders in both languages', () => {
    expect(translate('vi', 'not a known sentence {n}', { n: 3 })).toBe('not a known sentence 3');
    expect(translate('en', '{n} tiles', { n: 2 })).toBe('2 tiles');
    expect(translate('vi', '{n} tiles', { n: 2 })).toBe('2 tile');
  });
});
