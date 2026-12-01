import { useEffect, useId, useRef, useState } from 'react';
import { CircleHelp } from 'lucide-react';
import { useT } from '../i18n';

/**
 * A short line with the long explanation folded behind the same "?" affordance the glossary uses (plan-system 10.6).
 *
 * `Term` does this for a fixed glossary entry; this does it for a sentence that belongs to one place on one page.
 * The mechanics are deliberately identical, so a reader learns one control: Enter/Space opens a non-modal popover
 * that describes the button, Escape or a second press closes it and keeps focus, a click outside closes it.
 *
 * **What may be folded.** Only an explanation the reader can do without at a glance. A scientific limit that must
 * be read *before* the numbers — the domain status, the evidence label, the warnings — stays in the open (R-1,
 * W-2, W-5), and nothing here is ever the only copy of an attribution or a disclaimer: the folded text is also in
 * the provenance block and in every export.
 */
export function Explain({ label, children, testId }: {
  /** The short line that stays visible. */
  label: React.ReactNode;
  /** The full explanation, shown when the reader asks for it. */
  children: React.ReactNode;
  testId?: string;
}) {
  const [open, setOpen] = useState(false);
  const t = useT();
  const pid = useId();
  const wrap = useRef<HTMLSpanElement>(null);
  const btn = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (!open) return undefined;
    const onDoc = (e: MouseEvent) => { if (wrap.current && !wrap.current.contains(e.target as Node)) setOpen(false); };
    document.addEventListener('mousedown', onDoc);
    return () => document.removeEventListener('mousedown', onDoc);
  }, [open]);
  return (
    <span className="term" ref={wrap} data-testid={testId}>
      {label}
      <button
        ref={btn}
        type="button"
        className="term__button"
        aria-label={t('More about this')}
        aria-expanded={open}
        aria-controls={pid}
        aria-describedby={open ? pid : undefined}
        onClick={() => setOpen((o) => !o)}
        onKeyDown={(e) => {
          if (e.key === 'Escape' && open) { e.preventDefault(); e.stopPropagation(); setOpen(false); btn.current?.focus(); }
        }}
        data-testid={testId ? `${testId}-button` : undefined}
      >
        <CircleHelp size={14} aria-hidden="true" />
      </button>
      <span id={pid} role="note" className="term__popover" hidden={!open} data-testid={testId ? `${testId}-text` : undefined}>
        {children}
      </span>
    </span>
  );
}
