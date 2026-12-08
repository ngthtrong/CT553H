/**
 * Vietnamese entries of the interface (plan-system 5.3): one JSON table per area, key = the English sentence used in
 * the code (see i18n/index.ts). Scientific limitation texts are listed for review in
 * system/app/i18n-review-2026-11-29.md; keep the meaning and the strength of every limit when editing an entry.
 * `tests/i18n.test.ts` fails when two tables give one English key different translations.
 */
import account from './vi/account.json';
import admin from './vi/admin.json';
import analysis from './vi/analysis.json';
import common from './vi/common.json';
import input from './vi/input.json';
import model from './vi/model.json';
import result from './vi/result.json';
import shell from './vi/shell.json';

export const VI_TABLES: Record<string, Record<string, string>> = { shell, common, input, result, analysis, model, account, admin };
export const VI: Record<string, string> = Object.assign({}, ...Object.values(VI_TABLES));
