import { useCallback, useSyncExternalStore } from 'react';
import { VI } from './vi';

/**
 * English–Vietnamese interface (plan-system 5.3, 29 Nov 2026). A light layer, no library:
 *
 * - **The English sentence is the key.** `t('Show as a table')` returns the Vietnamese entry when the language is
 *   Vietnamese and one exists, the English sentence otherwise. A missing entry therefore shows English, never an
 *   empty string or a key name, and `tests/i18n.test.ts` lists every literal passed to `t()` that has no entry.
 * - `{name}` placeholders are filled from `vars` in both languages.
 * - Only the language code is stored (`df-lang`), never anything the reader typed (NFR-09).
 * - **What is not translated:** exports, snapshots, provenance records and the stored labels sent by the API
 *   (model id, evidence label, event definition) stay in English so a file matches the record it came from. Scientific
 *   notation (PSI, ΔPSI, P(ΔPSI ≥ 1), residue names) is the same in both languages.
 * - Limitation labels and warnings have a Vietnamese text that must keep the same meaning and strength; the
 *   translations awaiting review are listed in `system/app/i18n-review-2026-11-29.md`.
 */
export type Lang = 'en' | 'vi';
export const LANGS: { code: Lang; label: string }[] = [
  { code: 'en', label: 'English' },
  { code: 'vi', label: 'Tiếng Việt' },
];
const KEY = 'df-lang';

function readStored(): Lang {
  try {
    return window.localStorage.getItem(KEY) === 'vi' ? 'vi' : 'en';
  } catch {
    return 'en';
  }
}

let current: Lang = typeof window === 'undefined' ? 'en' : readStored();
const listeners = new Set<() => void>();

function applyLang(lang: Lang): void {
  if (typeof document !== 'undefined') document.documentElement.lang = lang;
}
applyLang(current);

export function setLang(lang: Lang): void {
  current = lang;
  try {
    if (lang === 'en') window.localStorage.removeItem(KEY);
    else window.localStorage.setItem(KEY, lang);
  } catch {
    // storage unavailable: the choice lasts for this page only
  }
  applyLang(lang);
  listeners.forEach((l) => l());
}

export function getLang(): Lang {
  return current;
}

/** For tests: forget the stored choice and return to English. */
export function resetLang(): void {
  setLang('en');
}

function subscribe(l: () => void): () => void {
  listeners.add(l);
  return () => listeners.delete(l);
}

export type Vars = Record<string, string | number>;

/**
 * Marks an English sentence kept in a constant (a menu entry, a status label) as translatable: the value is unchanged
 * and is translated where it is shown, with `t(value)`. The marker lets `tests/i18n.test.ts` find it in the source.
 */
export const msg = (text: string): string => text;

/** Translate outside React (e.g. a value computed in an event handler). */
export function translate(lang: Lang, text: string, vars?: Vars): string {
  const base = lang === 'vi' ? VI[text] ?? text : text;
  return vars ? base.replace(/\{(\w+)\}/g, (m, k: string) => (k in vars ? String(vars[k]) : m)) : base;
}

/**
 * Translate in the current language without a hook, for texts in render code of the secondary screens. `App`
 * subscribes to the language, so the whole tree renders again on a change and these calls follow it.
 */
export function tx(text: string, vars?: Vars): string {
  return translate(current, text, vars);
}

export function useLang(): [Lang, (l: Lang) => void] {
  const lang = useSyncExternalStore(subscribe, getLang, () => 'en' as Lang);
  return [lang, setLang];
}

/** The translation function of the current language; re-renders the component when the language changes. */
export function useT(): (text: string, vars?: Vars) => string {
  const [lang] = useLang();
  return useCallback((text: string, vars?: Vars) => translate(lang, text, vars), [lang]);
}
