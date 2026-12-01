import { useEffect, useId, useRef, useState } from 'react';
import { CircleHelp } from 'lucide-react';
import { GLOSSARY, type GlossaryId } from '../lib/glossary';
import { useT } from '../i18n';

/**
 * A glossary term with a "?" button (plan-system 5.1): Enter/Space opens a non-modal popover described by the button
 * (aria-describedby), Escape or a second press closes it and keeps the focus on the button, a click outside closes it.
 */
export function Term({ id, children }: { id: GlossaryId; children?: React.ReactNode }) {
  const g = GLOSSARY[id];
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
    <span className="term" ref={wrap}>
      {children ?? t(g.term)}
      <button
        ref={btn}
        type="button"
        className="term__button"
        aria-label={t('What is {term}?', { term: t(g.term) })}
        aria-expanded={open}
        aria-controls={pid}
        aria-describedby={open ? pid : undefined}
        onClick={() => setOpen((o) => !o)}
        onKeyDown={(e) => { if (e.key === 'Escape' && open) { e.preventDefault(); e.stopPropagation(); setOpen(false); btn.current?.focus(); } }}
        data-testid={`term-${id}`}
      >
        <CircleHelp size={14} aria-hidden="true" />
      </button>
      <span id={pid} role="note" className="term__popover" hidden={!open}>
        <strong>{t(g.term)}.</strong> {t(g.text)}
      </span>
    </span>
  );
}

/**
 * The terms used on the result page. Since 29 Nov 2026 one "Terms" button opens the row of seven glossary entries
 * instead of the row always taking a line above the matrix; each entry keeps its own "?" popover (UX-03).
 */
export function GlossaryBar() {
  const [open, setOpen] = useState(false);
  const rowId = useId();
  const t = useT();
  return (
    <div className="glossary-bar muted" data-testid="glossary-bar">
      <button type="button" className="link" aria-expanded={open} aria-controls={rowId} onClick={() => setOpen((o) => !o)} data-testid="glossary-toggle">
        {t('Terms used on this page')}
      </button>
      <p id={rowId} hidden={!open} style={{ margin: '0.25rem 0 0' }}>
        {(['psi', 'dpsi', 'tile', 'domain', 'calibration', 'raw', 'top10'] as GlossaryId[]).map((id, i) => (
          <span key={id}>{i > 0 ? ' · ' : ''}<Term id={id} /></span>
        ))}
      </p>
    </div>
  );
}
