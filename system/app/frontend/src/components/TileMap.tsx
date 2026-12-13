import { useRef, useState } from 'react';
import type { TileSummary } from '../api/types';
import { STATUS } from '../lib/domain';
import { getLang, msg, translate, useT } from '../i18n';

const GLYPH = { solid: '●', hatched: '▨', dotted: '◌', empty: '○' } as const;

export function tileDescription(t: TileSummary): string {
  const tr = (s: string, vars?: Record<string, string | number>) => translate(getLang(), s, vars);
  const s = STATUS[t.domain_status];
  const psi = t.psi_wt_measured !== null && t.psi_wt_measured !== undefined ? `, ${tr('tile PSI {psi}', { psi: t.psi_wt_measured.toFixed(2) })}` : '';
  return `${tr('tile {n}, residues {start}–{end}', { n: t.tile_index, start: t.start_pos, end: t.end_pos })}, ${tr(s.label).toLowerCase()}${psi}${t.scorable ? '' : `, ${tr('cannot be scored')}`}`;
}

export function DomainLegend() {
  const t = useT();
  return (
    <ul className="legend" aria-label={t('Legend of the tile map')} style={{ listStyle: 'none', padding: 0 }}>
      <li><span className="swatch solid" aria-hidden="true" /> ● {t('in domain')}</li>
      <li><span className="swatch hatched" aria-hidden="true" /> ▨ {t('outside the domain')}</li>
      <li><span className="swatch dotted" aria-hidden="true" /> ◌ {t('unreliable measurement')}</li>
      <li><span className="swatch empty" aria-hidden="true" /> ○ {t('unknown (no marker)')}</li>
      <li>{t('p = predicted, not measured')}</li>
    </ul>
  );
}

interface Props {
  tiles: TileSummary[];
  selected?: number | null;
  onSelect: (index: number) => void;
}

/** One box per tile, N to C terminus. A radio group with roving focus; patterns repeat the colour (ui-design §3.2). */
export function TileMap({ tiles, selected = null, onSelect }: Props) {
  const translateText = useT();   // `t` names a tile in the callbacks below
  const enabled = tiles.filter((t) => t.scorable);
  const firstEnabled = enabled[0]?.tile_index;
  const [focusIdx, setFocusIdx] = useState<number | null>(selected);
  const refs = useRef(new Map<number, HTMLButtonElement>());
  const tabStop = focusIdx !== null && tiles.some((t) => t.tile_index === focusIdx && t.scorable) ? focusIdx : (selected ?? firstEnabled);

  function move(from: number, delta: number | 'start' | 'end') {
    const idxs = enabled.map((t) => t.tile_index);
    if (idxs.length === 0) return;
    let next: number | undefined;
    if (delta === 'start') next = idxs[0];
    else if (delta === 'end') next = idxs[idxs.length - 1];
    else {
      const pos = idxs.indexOf(from);
      next = idxs[Math.min(idxs.length - 1, Math.max(0, pos + delta))];
    }
    if (next !== undefined) {
      setFocusIdx(next);
      refs.current.get(next)?.focus();
    }
  }

  function onKeyDown(e: React.KeyboardEvent, t: TileSummary) {
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
      e.preventDefault();
      move(t.tile_index, 1);
    } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
      e.preventDefault();
      move(t.tile_index, -1);
    } else if (e.key === 'Home') {
      e.preventDefault();
      move(t.tile_index, 'start');
    } else if (e.key === 'End') {
      e.preventDefault();
      move(t.tile_index, 'end');
    }
  }

  return (
    <div role="radiogroup" aria-label={translateText(msg('Tiles of the protein, {n} in order from the N to the C terminus'), { n: tiles.length })} className="tilemap">
      {tiles.map((t) => {
        const s = STATUS[t.domain_status];
        const label = tileDescription(t);
        return (
          <button
            key={t.tile_index}
            ref={(el) => {
              if (el) refs.current.set(t.tile_index, el);
              else refs.current.delete(t.tile_index);
            }}
            type="button"
            role="radio"
            className={`tile ${s.pattern}`}
            aria-checked={selected === t.tile_index}
            aria-disabled={!t.scorable || undefined}
            aria-label={label}
            title={label}
            tabIndex={t.tile_index === tabStop ? 0 : -1}
            onFocus={() => t.scorable && setFocusIdx(t.tile_index)}
            onKeyDown={(e) => onKeyDown(e, t)}
            onClick={() => t.scorable && onSelect(t.tile_index)}
          >
            <span aria-hidden="true">{t.tile_index}</span>
            {/* 10.1: the glyph the legend promises, drawn in the box itself. It used to exist only for screen
                readers, so a sighted reader had to tell the four states apart by a border style alone. */}
            <span className="tile__glyph" aria-hidden="true">{GLYPH[s.pattern]}</span>
            {s.predicted && (
              <span className="p" aria-hidden="true">
                p
              </span>
            )}
            <span className="visually-hidden">{GLYPH[s.pattern]}</span>
          </button>
        );
      })}
    </div>
  );
}
