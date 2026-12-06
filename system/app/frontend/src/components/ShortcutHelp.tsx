import { useEffect, useMemo, useState } from 'react';
import { Keyboard } from 'lucide-react';
import { setShortcutsEnabled, shortcutsEnabled, useShortcuts } from '../lib/shortcuts';
import { Button, Dialog } from './ui';
import { msg, useT } from '../i18n';

const LIST: [string, string][] = [
  ['?', msg('Show this list')],
  ['/', msg('Go to the search or filter field of the page')],
  ['v', msg('Next view of the matrix (probability, raw score, seed spread)')],
  ['t', msg('Switch between the heatmap and the table view')],
  [msg('Arrow keys, Home, End'), msg('Move inside the matrix; Enter selects a cell, Escape leaves it')],
  ['Alt+Shift+P', msg('Presentation mode on/off')],
];

/** "?" opens the list of keyboard shortcuts (plan-system 5.2), where single-key shortcuts can be turned off. */
export function ShortcutHelp({
  open: controlledOpen,
  onOpenChange,
  hideTrigger = false,
}: {
  open?: boolean;
  onOpenChange?: (open: boolean) => void;
  hideTrigger?: boolean;
} = {}) {
  const t = useT();
  const [uncontrolledOpen, setUncontrolledOpen] = useState(false);
  const open = controlledOpen ?? uncontrolledOpen;
  const setOpen = useMemo(
    () => onOpenChange ?? setUncontrolledOpen,
    [onOpenChange],
  );
  const [on, setOn] = useState(shortcutsEnabled);
  useEffect(() => {
    const sync = () => setOn(shortcutsEnabled());
    window.addEventListener('df-shortcuts-changed', sync);
    return () => window.removeEventListener('df-shortcuts-changed', sync);
  }, []);
  const map = useMemo(() => ({
    '?': () => setOpen(true),
    '/': () => document.querySelector<HTMLElement>('main [role="combobox"], main input[type="search"], main [data-shortcut-search]')?.focus(),
  }), [setOpen]);
  useShortcuts(map);
  return (
    <>
      {!hideTrigger && (
        <button
          type="button"
          className="ui-icon-button"
          onClick={() => setOpen(true)}
          aria-keyshortcuts="?"
          aria-label={t('Keyboard shortcuts')}
          title={t('Keyboard shortcuts')}
          data-testid="shortcut-help-button"
        >
          <Keyboard size={18} aria-hidden="true" />
        </button>
      )}
      <Dialog open={open} title={t('Keyboard shortcuts')} onClose={() => setOpen(false)} actions={<Button onClick={() => setOpen(false)}>{t('Close')}</Button>}>
        <label className="row">
          <input type="checkbox" checked={on} onChange={(e) => { setShortcutsEnabled(e.target.checked); setOn(e.target.checked); }} />
          {t('Use single-key shortcuts (turn off if they get in the way of your screen reader or dictation)')}
        </label>
        <table className="data" data-testid="shortcut-list">
          <caption className="visually-hidden">{t('Keyboard shortcuts')}</caption>
          <thead><tr><th scope="col">{t('Key')}</th><th scope="col">{t('Action')}</th></tr></thead>
          <tbody>{LIST.map(([k, v]) => <tr key={k}><td><kbd>{t(k)}</kbd></td><td>{t(v)}</td></tr>)}</tbody>
        </table>
        <p className="muted">{t('Single-key shortcuts do nothing while you type in a field.')}</p>
      </Dialog>
    </>
  );
}
