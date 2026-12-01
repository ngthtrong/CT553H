import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { AMINO_ACIDS, N_CELLS, TILE_LENGTH } from '../api/types';
import type { Cell, ClinvarVariant, MeasuredCell, TileInfo, UniprotFeature } from '../api/types';
import { Explain } from './Explain';
import { FeatureLegend, describeFeature, featuresAt, splitFeatures } from './FeatureTrack';
import { probabilityColor, rawScoreColor, spreadColor } from '../lib/colors';
import { SPREAD_LABEL } from '../lib/spread';
import { fmtProb, fmtScore } from '../lib/format';
import type { ScaleMode } from './ScaleToggle';
import { prettyEvent } from '../lib/labels';
import { aaClass } from '../lib/aminoacids';
import { SourceNote } from './SourceNote';
import { msg, useT } from '../i18n';

const CELL = 28;
const LABEL_W = 76;
const HEAD_H = 28;
const COLS = AMINO_ACIDS.length;

export const cellKey = (position: number, aa: string): string => `${position}:${aa}`;

type Clinsig = ClinvarVariant['clinsig'];
export const CLINVAR_LABEL: Record<Clinsig, string> = {
  pathogenic: msg('pathogenic'),
  likely_pathogenic: msg('likely pathogenic'),
  vus: msg('uncertain significance'),
  likely_benign: msg('likely benign'),
  benign: msg('benign'),
  conflicting: msg('conflicting interpretations'),
  other: msg('other'),
};

/** A different shape per class, so that the class does not depend on colour (ui-design §5). */
function Glyph({ clinsig, cx, cy }: { clinsig: Clinsig; cx: number; cy: number }) {
  const r = 6;
  switch (clinsig) {
    case 'pathogenic':
      return <path className="glyph filled" d={`M${cx} ${cy - r}L${cx + r} ${cy}L${cx} ${cy + r}L${cx - r} ${cy}Z`} />;
    case 'likely_pathogenic':
      return <path className="glyph" d={`M${cx} ${cy - r}L${cx + r} ${cy}L${cx} ${cy + r}L${cx - r} ${cy}Z`} />;
    case 'vus':
      return <circle className="glyph" cx={cx} cy={cy} r={r - 1} />;
    case 'likely_benign':
      return <path className="glyph" d={`M${cx} ${cy - r}L${cx + r} ${cy + r}L${cx - r} ${cy + r}Z`} />;
    case 'benign':
      return <path className="glyph filled" d={`M${cx} ${cy - r}L${cx + r} ${cy + r}L${cx - r} ${cy + r}Z`} />;
    case 'conflicting':
      return <rect className="glyph" x={cx - r + 1} y={cy - r + 1} width={2 * r - 2} height={2 * r - 2} />;
    default:
      return <path className="glyph" d={`M${cx - r} ${cy - r}L${cx + r} ${cy + r}M${cx + r} ${cy - r}L${cx - r} ${cy + r}`} />;
  }
}

export function ClinvarLegend({ classes }: { classes: Clinsig[] }) {
  const t = useT();
  if (classes.length === 0) return null;
  return (
    <ul className="legend" aria-label={t('ClinVar marker shapes')} style={{ listStyle: 'none', padding: 0 }}>
      {classes.map((c) => (
        <li key={c}>
          <svg width="16" height="16" viewBox="-2 -2 20 20" aria-hidden="true" className="heatmap" style={{ verticalAlign: 'middle' }}>
            <Glyph clinsig={c} cx={8} cy={8} />
          </svg>{' '}
          {t(CLINVAR_LABEL[c])}
        </li>
      ))}
    </ul>
  );
}

interface Props {
  cells: Cell[];
  tile: TileInfo;
  mode: ScaleMode;
  eventDefinition: string;
  /** The shortlist of this analysis (7.4b): pinning from the inspector writes the same list as the ranking table */
  pinned?: string[];
  onTogglePin?: (cellKey: string) => void;
  measured?: MeasuredCell[];
  clinvar?: ClinvarVariant[];
  /** Attribution + disclaimer, repeated in the detail card for ClinVar variants (rule W-6). */
  clinvarNote?: string;
  /** The same credit in one short line; the full wording above is behind "?" (30 Nov 2026). */
  clinvarShort?: string;
  featureShort?: string;
  /** Filter the ranking to one position, from the cell details (30 Nov 2026). */
  onShowPosition?: (position: number) => void;
  /** plan-system 2.4: UniProt features overlapping the tile, named per position in the cell description. */
  features?: UniprotFeature[];
  /** Attribution of the feature source, repeated in the detail card when a feature is named (rule W-6). */
  featureNote?: string;
  /**
   * plan-system 10.3: what is known about a cell, whether or not its layer is switched on. The overlay drawings
   * stay tied to the toggles (`measured`, `clinvar`, `features`); the inspector may still name a pathogenic
   * variant at the cell the reader just clicked. Undefined means "not fetched", which the card says plainly
   * rather than implying there is nothing.
   */
  knownClinvar?: ClinvarVariant[];
  knownFeatures?: UniprotFeature[];
  /** 29 Nov 2026: measured ΔPSI of the tile as known to the inspector, whether or not the outline layer is on. */
  knownMeasured?: MeasuredCell[];
  /**
   * What the inspector says for a lookup it does not have (yet): "loading…", "not available for a typed sequence",
   * "not recorded with this analysis", … Set by the page, which knows why the data is missing.
   */
  lookupNotes?: { measured: string; clinvar: string; features: string };
  /** Bring a cell into view and give it the keyboard focus: set when the reader picks it in a list (29 Nov 2026). */
  reveal?: { key: string; nonce: number } | null;
  /** 1-based position in the protein of tile position 1, for naming a residue the way the rest of biology does. */
  proteinStart?: number | null;
  featureRelease?: string | null;
  referenceRelease?: string | null;
  selectedKey: string | null;
  onSelect: (c: Cell) => void;
  /** Drawn beside the matrix with the same row height and header offset, so its rows line up with positions 1-28. */
  track?: ReactNode;
}

/**
 * 28 x 19 effect matrix as one SVG (ui-design §7). It is an ARIA grid with a single tab stop and arrow-key
 * navigation; selection and hover do not re-render the 560 cells beyond the two outline rectangles.
 */
export function Heatmap({ cells, tile, mode, eventDefinition: rawEvent, pinned, onTogglePin, measured, clinvar, clinvarNote, clinvarShort, featureShort, onShowPosition, features, featureNote, featureRelease, referenceRelease, knownClinvar, knownFeatures, knownMeasured, lookupNotes, reveal, proteinStart, selectedKey, onSelect, track }: Props) {
  const eventDefinition = prettyEvent(rawEvent);
  const t = useT();
  const byKey = useMemo(() => new Map(cells.map((c) => [cellKey(c.position, c.mut_aa), c])), [cells]);
  const measuredBy = useMemo(() => new Map((measured ?? []).map((m) => [cellKey(m.position, m.mut_aa), m])), [measured]);
  const knownMeasuredBy = useMemo(() => new Map((knownMeasured ?? measured ?? []).map((m) => [cellKey(m.position, m.mut_aa), m])), [knownMeasured, measured]);
  const clinvarBy = useMemo(() => {
    const m = new Map<string, ClinvarVariant[]>();
    for (const v of clinvar ?? []) {
      const k = cellKey(v.position, v.alt_aa);
      m.set(k, [...(m.get(k) ?? []), v]);
    }
    return m;
  }, [clinvar]);
  const knownClinvarBy = useMemo(() => {
    const m = new Map<string, ClinvarVariant[]>();
    for (const v of knownClinvar ?? []) {
      const k = cellKey(v.position, v.alt_aa);
      m.set(k, [...(m.get(k) ?? []), v]);
    }
    return m;
  }, [knownClinvar]);
  /** Mean of the 19 substitutions of each position, so a cell can be read against its own position (10.3). */
  const positionMean = useMemo(() => {
    const sum = new Map<number, { total: number; n: number }>();
    for (const c of cells) {
      const e = sum.get(c.position) ?? { total: 0, n: 0 };
      sum.set(c.position, { total: e.total + c.p_dpsi_ge_1_calibrated, n: e.n + 1 });
    }
    return new Map([...sum].map(([k, v]) => [k, v.total / Math.max(1, v.n)]));
  }, [cells]);
  /** Rank of each substitution among the 19 of its own position (30 Nov 2026), from the rank in the tile. */
  const positionRank = useMemo(() => {
    const byPos = new Map<number, Cell[]>();
    for (const c of cells) byPos.set(c.position, [...(byPos.get(c.position) ?? []), c]);
    const out = new Map<string, { rank: number; n: number }>();
    for (const list of byPos.values()) {
      list.sort((a, b) => a.rank_in_tile - b.rank_in_tile)
        .forEach((c, i) => out.set(cellKey(c.position, c.mut_aa), { rank: i + 1, n: list.length }));
    }
    return out;
  }, [cells]);
  const pinnedSet = useMemo(() => new Set(pinned ?? []), [pinned]);
  const limit = useMemo(() => Math.max(0, ...cells.map((c) => Math.abs(c.score_dpsi_raw))), [cells]);
  const spreadLimit = useMemo(() => Math.max(0, ...cells.map((c) => c.score_seed_sd ?? 0)), [cells]);

  const [focus, setFocus] = useState<{ r: number; c: number }>({ r: 0, c: 0 });
  const [active, setActive] = useState<{ r: number; c: number } | null>(null);
  const refs = useRef(new Map<string, SVGRectElement>());
  const seq = tile.sequence;

  const fill = (c: Cell) =>
    mode === 'prob' ? probabilityColor(c.p_dpsi_ge_1_calibrated)
    : mode === 'spread' ? spreadColor(c.score_seed_sd ?? 0, spreadLimit)
    : rawScoreColor(c.score_dpsi_raw, limit);
  /** "seed spread (not a confidence interval) SD …, seeds min … to max …" when the cell has it. */
  const spreadText = (c: Cell) =>
    typeof c.score_seed_sd === 'number' && typeof c.score_seed_min === 'number' && typeof c.score_seed_max === 'number'
      ? t('seed spread (not a confidence interval) SD {sd}, seeds from {min} to {max}', { sd: fmtScore(c.score_seed_sd), min: fmtScore(c.score_seed_min), max: fmtScore(c.score_seed_max) })
      : null;

  // A cell picked in the ranking, the top-k list or the shortlist is brought into view and focused, so the reader
  // lands on it and can carry on with the arrow keys (29 Nov 2026). Runs once per pick (`nonce`), not per render.
  const revealed = useRef(0);
  useEffect(() => {
    if (!reveal || reveal.nonce === revealed.current) return;
    revealed.current = reveal.nonce;
    const [p, aa] = reveal.key.split(':');
    const r = Number(p) - 1;
    const c = AMINO_ACIDS.indexOf(aa ?? '');
    if (r < 0 || c < 0) return;
    setFocus({ r, c });
    const el = refs.current.get(`${r}:${c}`);
    if (!el) return;
    const reduce = typeof window.matchMedia === 'function' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    el.scrollIntoView?.({ block: 'center', inline: 'nearest', behavior: reduce ? 'auto' : 'smooth' });
    el.focus({ preventScroll: true });
  }, [reveal]);

  function describe(r: number, col: number): string {
    const pos = r + 1;
    const wt = seq.charAt(r);
    const aa = AMINO_ACIDS.charAt(col);
    const ftHere = featuresAt(features, pos);
    const ftText = ftHere.length > 0 ? `, UniProt: ${ftHere.map((f) => f.kind).join(', ')}` : '';
    if (aa === wt) return `${t('position {pos}, wild type {wt}, no substitution', { pos, wt })}${ftText}`;
    const c = byKey.get(cellKey(pos, aa));
    if (!c) return `${t('position {pos}, {wt} to {aa}, no value', { pos, wt, aa })}${ftText}`;
    let s = t('position {pos}, {wt} to {aa}, probability {event} {p}, raw score {raw}, rank {rank} of {n}', {
      pos, wt, aa, event: eventDefinition, p: fmtProb(c.p_dpsi_ge_1_calibrated), raw: fmtScore(c.score_dpsi_raw), rank: c.rank_in_tile, n: N_CELLS,
    });
    const sp = spreadText(c);
    if (sp) s += `, ${sp}`;
    const m = measuredBy.get(cellKey(pos, aa));
    if (m) s += `, ${t('measured ΔPSI {v}', { v: m.delta_psi.toFixed(2) })}`;
    const v = clinvarBy.get(cellKey(pos, aa));
    if (v) s += `, ClinVar: ${v.map((x) => t(CLINVAR_LABEL[x.clinsig])).join(', ')}`;
    s += ftText;
    if (pinnedSet.has(cellKey(pos, aa))) s += `, ${t('pinned')}`;
    return s;
  }

  function moveTo(r: number, c: number) {
    const rr = Math.min(TILE_LENGTH - 1, Math.max(0, r));
    const cc = Math.min(COLS - 1, Math.max(0, c));
    setFocus({ r: rr, c: cc });
    refs.current.get(`${rr}:${cc}`)?.focus();
  }

  function onKeyDown(e: React.KeyboardEvent, r: number, c: number) {
    switch (e.key) {
      case 'ArrowRight': e.preventDefault(); moveTo(r, c + 1); break;
      case 'ArrowLeft': e.preventDefault(); moveTo(r, c - 1); break;
      case 'ArrowDown': e.preventDefault(); moveTo(r + 1, c); break;
      case 'ArrowUp': e.preventDefault(); moveTo(r - 1, c); break;
      case 'Home': e.preventDefault(); moveTo(r, 0); break;
      case 'End': e.preventDefault(); moveTo(r, COLS - 1); break;
      case 'Enter':
      case ' ': {
        e.preventDefault();
        const cell = byKey.get(cellKey(r + 1, AMINO_ACIDS.charAt(c)));
        if (cell) onSelect(cell);
        break;
      }
      case 'Escape': {
        // Leave the grid: move focus to the region around it.
        (e.currentTarget.closest('[data-heatmap-region]') as HTMLElement | null)?.focus();
        break;
      }
      default:
    }
  }

  function selectedPos(k: string): { r: number; c: number } | null {
    const [p, aa] = k.split(':');
    const c = AMINO_ACIDS.indexOf(aa ?? '');
    return p && c >= 0 ? { r: Number(p) - 1, c } : null;
  }

  const width = LABEL_W + COLS * CELL;
  const height = HEAD_H + TILE_LENGTH * CELL;
  const selPos = selectedKey ? selectedPos(selectedKey) : null;
  const classesPresent = Array.from(new Set((clinvar ?? []).map((v) => v.clinsig)));

  // Colour bar stops (probability or raw score), computed from the same functions as the cells.
  const stops = Array.from({ length: 11 }, (_, i) => {
    const t = i / 10;
    return mode === 'prob' ? probabilityColor(t) : mode === 'spread' ? spreadColor(t * (spreadLimit || 1), spreadLimit) : rawScoreColor((t * 2 - 1) * (limit || 1), limit);
  });

  // 29 Nov 2026: the card stays on the selected cell while the pointer moves; the hovered cell gets one quick line.
  const shown = selPos ?? active;
  const detail = shown ? detailFor(shown.r, shown.c) : null;
  const hover = selPos && active && (active.r !== selPos.r || active.c !== selPos.c) ? quickLine(active.r, active.c) : null;

  function quickLine(r: number, col: number): string {
    const pos = r + 1;
    const wt = seq.charAt(r);
    const aa = AMINO_ACIDS.charAt(col);
    if (aa === wt) return t('Pointer: position {pos}, wild type {wt}', { pos, wt });
    const c = byKey.get(cellKey(pos, aa));
    return c
      ? t('Pointer: {name} · {event} {p} · raw {raw} · rank {rank}', { name: `${wt}${pos}${aa}`, event: eventDefinition, p: fmtProb(c.p_dpsi_ge_1_calibrated), raw: fmtScore(c.score_dpsi_raw), rank: c.rank_in_tile })
      : t('Pointer: {name}, no value', { name: `${wt}${pos}${aa}` });
  }

  function detailFor(r: number, col: number) {
    const pos = r + 1;
    const wt = seq.charAt(r);
    const aa = AMINO_ACIDS.charAt(col);
    // 10.3: the inspector shows what is known, not only what is drawn; since 29 Nov the page looks it up when a
    // cell is selected, and `lookupNotes` says why something is missing (loading, typed sequence, not recorded).
    const featureList = knownFeatures ?? features;
    const ft = featuresAt(featureList, pos);
    const residue = typeof proteinStart === 'number' ? proteinStart + pos - 1 : null;
    if (aa === wt) return { kind: 'wt' as const, text: t('Position {pos}: wild type {wt}. There is no substitution in this cell.', { pos, wt }) };
    const c = byKey.get(cellKey(pos, aa));
    if (!c) return { kind: 'empty' as const, text: t('Position {pos}, {wt} to {aa}: no value.', { pos, wt, aa }) };
    const clinvarList = knownClinvar ?? clinvar;
    const v = (knownClinvar !== undefined ? knownClinvarBy : clinvarBy).get(cellKey(pos, aa)) ?? [];
    const measuredList = knownMeasured ?? measured;
    const m = knownMeasuredBy.get(cellKey(pos, aa));
    const percentile = Math.max(1, Math.round((c.rank_in_tile / N_CELLS) * 100));
    const mean = positionMean.get(pos);
    const atPos = positionRank.get(cellKey(pos, aa));
    const from = aaClass(wt);
    const to = aaClass(aa);
    return {
      kind: 'cell' as const,
      cell: c,
      name: `${wt}${pos}${aa}`,
      proteinName: residue !== null ? `p.${wt}${residue}${aa}` : null,
      position: pos,
      change: from && to
        ? (from === to
          ? t('{wt} → {aa} · both {cls}', { wt, aa, cls: t(from) })
          : t('{wt} → {aa} · {from} → {to}', { wt, aa, from: t(from), to: t(to) }))
        : `${wt} → ${aa}`,
      rankAtPosition: atPos ? t('{rank} of {n}', { rank: atPos.rank, n: atPos.n }) : null,
      key: cellKey(pos, aa),
      where: residue !== null ? t('{pos} in the tile · residue {residue}', { pos, residue }) : t('{pos} in the tile', { pos }),
      rank: t('{rank} of {n} · top {pct} %', { rank: c.rank_in_tile, n: N_CELLS, pct: percentile }),
      mean: mean === undefined ? null : fmtProb(mean),
      spread: typeof c.score_seed_sd === 'number' && typeof c.score_seed_min === 'number' && typeof c.score_seed_max === 'number'
        ? { sd: c.score_seed_sd, min: c.score_seed_min, max: c.score_seed_max } : null,
      measured: m ? m.delta_psi.toFixed(2)
        : measuredList === undefined ? (lookupNotes?.measured ?? t('not looked up'))
          : measuredList.length === 0 ? t('no measured data for this tile') : t('not measured'),
      hasMeasured: m !== undefined,
      variants: v,
      clinvarKnown: clinvarList !== undefined,
      features: ft,
      featuresKnown: featureList !== undefined,
    };
  }
  return (
    <div data-heatmap-region tabIndex={-1}>
      <div className="row" style={{ margin: '0.5rem 0' }}>
        <div>
          <div
            className="colorbar"
            data-testid="colorbar"
            style={{ background: `linear-gradient(90deg, ${stops.join(', ')})` }}
            role="img"
            aria-label={mode === 'prob' ? t('Colour bar from probability 0 on the left to 1 on the right') : mode === 'spread' ? t('Colour bar of the seed spread from 0 on the left to {max} on the right', { max: spreadLimit.toFixed(2) }) : t('Colour bar of the raw score from negative (orange) through 0 to positive (purple)')}
          />
          <div className="row muted" style={{ justifyContent: 'space-between', width: 260, gap: 0 }}>
            {mode === 'prob' ? (
              <><span>0</span><span>0.5</span><span>1</span></>
            ) : mode === 'spread' ? (
              <><span>0</span><span>{(spreadLimit / 2).toFixed(2)}</span><span>{spreadLimit.toFixed(2)}</span></>
            ) : (
              <><span>{(-limit).toFixed(2)}</span><span>0</span><span>{limit.toFixed(2)}</span></>
            )}
          </div>
        </div>
        {/* 10.6: one line in the open, the rest behind "?" — the same control as the glossary. */}
        <p className="muted" style={{ margin: 0, flex: 1, minWidth: 220 }} data-testid="scale-description">
          <Explain
            testId="scale-explain"
            label={mode === 'prob' ? eventDefinition
              : mode === 'spread' ? t('Seed spread')
                : t('Raw ΔPSI score')}
          >
            {mode === 'prob'
              ? t('Probability that the substitution raises PSI by at least one bin (weakens the degron signal) in this assay: {event}. The bar runs from 0 on the left to 1 on the right.', { event: eventDefinition })
              : mode === 'spread'
                ? `${t(SPREAD_LABEL)} ${t('The bar runs from 0 on the left to the largest spread in this tile on the right.')}`
                : t('Raw score: regression output of ΔPSI, not a probability. Orange is negative, purple is positive.')}
          </Explain>
        </p>
      </div>

      <div className="hm-body">
      <div className="hm-figure">
      <div className="hm-row">
      <div className="heatmap-scroll">
        <svg className="heatmap" width={width} height={height} viewBox={`0 0 ${width} ${height}`} data-testid="heatmap">
          <defs>
            <pattern id="wt-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
              <rect width="6" height="6" style={{ fill: 'var(--bg)' }} />
              <line x1="0" y1="0" x2="0" y2="6" style={{ stroke: 'var(--text)', strokeWidth: 2 }} />
            </pattern>
          </defs>
          <g role="grid" aria-label={t('Predicted effect of each substitution. Rows are positions of the tile, columns are the substituted amino acids.')} aria-rowcount={TILE_LENGTH + 1} aria-colcount={COLS + 1}>
            <g role="row" aria-rowindex={1}>
              <text role="columnheader" x={4} y={HEAD_H - 8} aria-label={t('Position and wild type')}>pos</text>
              {AMINO_ACIDS.split('').map((aa, c) => (
                <text key={aa} role="columnheader" x={LABEL_W + c * CELL + CELL / 2} y={HEAD_H - 8} textAnchor="middle">
                  {aa}
                </text>
              ))}
            </g>
            {seq.split('').map((wt, r) => (
              <g key={r} role="row" aria-rowindex={r + 2}>
                <text role="rowheader" x={4} y={HEAD_H + r * CELL + CELL / 2 + 4}>
                  {String(r + 1).padStart(2, ' ')} {wt}
                </text>
                {AMINO_ACIDS.split('').map((aa, c) => {
                  const isWt = aa === wt;
                  const cell = isWt ? undefined : byKey.get(cellKey(r + 1, aa));
                  const x = LABEL_W + c * CELL;
                  const y = HEAD_H + r * CELL;
                  const key = `${r}:${c}`;
                  return (
                    <rect
                      key={key}
                      ref={(el) => {
                        if (el) refs.current.set(key, el);
                        else refs.current.delete(key);
                      }}
                      role="gridcell"
                      className="cell"
                      x={x}
                      y={y}
                      width={CELL}
                      height={CELL}
                      style={{ fill: isWt ? 'url(#wt-hatch)' : cell ? fill(cell) : 'var(--surface)' }}
                      tabIndex={focus.r === r && focus.c === c ? 0 : -1}
                      aria-label={describe(r, c)}
                      aria-selected={selectedKey === cellKey(r + 1, aa) ? true : undefined}
                      onFocus={() => {
                        setFocus({ r, c });
                        setActive({ r, c });
                      }}
                      onBlur={() => setActive(null)}
                      onMouseEnter={() => setActive({ r, c })}
                      onMouseLeave={() => setActive(null)}
                      onKeyDown={(e) => onKeyDown(e, r, c)}
                      onClick={() => {
                        setFocus({ r, c });
                        if (cell) onSelect(cell);
                      }}
                    >
                      <title>{describe(r, c)}</title>
                    </rect>
                  );
                })}
              </g>
            ))}
          </g>
          {/* Layers and outlines are drawn after the cells and ignore the pointer. */}
          {[...measuredBy.keys()].map((k) => {
            const [p, aa] = k.split(':');
            const c = AMINO_ACIDS.indexOf(aa ?? '');
            if (!p || c < 0) return null;
            const x = LABEL_W + c * CELL;
            const y = HEAD_H + (Number(p) - 1) * CELL;
            return <path key={`m${k}`} className="measured-ring" d={`M${x + 1} ${y + 1}h9l-9 9z`} />;
          })}
          {[...clinvarBy.entries()].map(([k, vs]) => {
            const [p, aa] = k.split(':');
            const c = AMINO_ACIDS.indexOf(aa ?? '');
            const v = vs[0];
            if (!p || c < 0 || !v) return null;
            return <Glyph key={`v${k}`} clinsig={v.clinsig} cx={LABEL_W + c * CELL + CELL - 9} cy={HEAD_H + (Number(p) - 1) * CELL + 9} />;
          })}
          {/* 30 Nov 2026: the shortlist is drawn on the matrix, a star in the lower-left corner of each pinned cell. */}
          {[...pinnedSet].map((k) => {
            const [p, aa] = k.split(':');
            const c = AMINO_ACIDS.indexOf(aa ?? '');
            if (!p || c < 0) return null;
            return <path key={`p${k}`} className="pin-mark" data-testid="pin-mark" d={starPath(LABEL_W + c * CELL + 8, HEAD_H + (Number(p) - 1) * CELL + CELL - 8, 6)} />;
          })}
          {selPos && <rect className="cell-selected" x={LABEL_W + selPos.c * CELL + 1} y={HEAD_H + selPos.r * CELL + 1} width={CELL - 2} height={CELL - 2} />}
          {active && <rect className="cell-focus" x={LABEL_W + active.c * CELL + 1} y={HEAD_H + active.r * CELL + 1} width={CELL - 2} height={CELL - 2} />}
        </svg>
      </div>
      {track && <div className="hm-track">{track}</div>}
      </div>
      <div className="hm-legends">
      {/* 30 Nov 2026: one row of keys with their marks instead of a sentence per mark. */}
      <ul className="hm-legend" aria-label={t('Matrix marks')} data-testid="matrix-legend">
        <li><LegendMark kind="wt" />{t('wild type')}</li>
        {measured && measured.length > 0 && <li><LegendMark kind="measured" />{t('measured ΔPSI')}</li>}
        {pinnedSet.size > 0 && <li><LegendMark kind="pin" />{t('pinned')}</li>}
        {splitFeatures(features).local.length > 0 && <li><LegendMark kind="band" />{t('UniProt feature (bands beside the matrix)')}</li>}
      </ul>
      <ClinvarLegend classes={classesPresent} />
      {features && features.length > 0 && (
        <FeatureLegend
          features={features}
          note={featureNote ?? ''}
          featureRelease={featureRelease ?? null}
          referenceRelease={referenceRelease ?? null}
        />
      )}
      </div>
      </div>

      <div className="cell-details hm-inspector" data-testid="cell-inspector">
        {hover && <div className="muted cell-details__hover" aria-hidden="true" data-testid="cell-hover">{hover}</div>}
        <div role="status" aria-live="polite" data-testid="cell-details">
        {!detail ? (
          <span className="muted">{t('Hover or focus a cell for its values; Enter or a click selects it.')}</span>
        ) : detail.kind !== 'cell' ? (
          <div>{detail.text}</div>
        ) : (
          <>
            {/* 30 Nov 2026: name, then the prediction, then outside evidence, then actions. Each value is a value;
                the explanation of a limit stays one short label in the open with its full sentence behind "?". */}
            <div className="cell-details__head">
              <h3 className="cell-details__title">
                <span className="mono">{detail.name}</span>
                {selectedKey === detail.key ? <span className="visually-hidden"> ({t('selected')})</span> : null}
              </h3>
              {detail.proteinName && <span className="mono muted" data-testid="cell-protein-name">{detail.proteinName}</span>}
            </div>
            <p className="cell-details__change" data-testid="cell-change">{detail.change}</p>
            <div className="cell-details__actions">
              {onTogglePin && (
                <button
                  type="button"
                  aria-pressed={pinned?.includes(detail.key) ?? false}
                  onClick={() => onTogglePin(detail.key)}
                  data-testid="inspector-pin"
                >
                  {pinned?.includes(detail.key) ? t('Unpin {name}', { name: detail.name }) : t('Pin {name}', { name: detail.name })}
                </button>
              )}
              {onShowPosition && (
                <button type="button" onClick={() => onShowPosition(detail.position)} data-testid="inspector-show-position">
                  {t('Rank position {pos}', { pos: detail.position })}
                </button>
              )}
            </div>
            <p className="cell-details__group">{t('Prediction')}</p>
            <dl className="kv cell-details__kv">
              <dt>{t('Position')}</dt><dd>{detail.where}</dd>
              <dt>{eventDefinition}</dt>
              <dd className="num">
                {fmtProb(detail.cell.p_dpsi_ge_1_calibrated)}
                <span className="pbar" aria-hidden="true"><span style={{ width: `${Math.round(detail.cell.p_dpsi_ge_1_calibrated * 100)}%` }} /></span>
              </dd>
              <dt>{t('Raw score')}</dt><dd className="num">{fmtScore(detail.cell.score_dpsi_raw)}</dd>
              <dt>{t('Rank')}</dt><dd className="nowrap">{detail.rank}</dd>
              {detail.rankAtPosition && (<><dt>{t('At this position')}</dt><dd data-testid="cell-rank-position">{detail.rankAtPosition}</dd></>)}
              {detail.mean !== null && (<><dt>{t('Mean at this position')}</dt><dd className="num" data-testid="cell-vs-position">{detail.mean}</dd></>)}
              <dt>{t('Top 10 % of tile')}</dt><dd data-testid="cell-top10">{detail.cell.top10pct_in_tile ? t('yes') : t('no')}</dd>
              {detail.spread && (
                <><dt>{t('Seed spread')}</dt>
                <dd data-testid="seed-spread-detail">
                  <Explain label={t('not a confidence interval')}>{t(SPREAD_LABEL)}</Explain>{' '}
                  {t('Seeds range from {min} to {max} (SD {sd}).', { min: fmtScore(detail.spread.min), max: fmtScore(detail.spread.max), sd: fmtScore(detail.spread.sd) })}
                </dd></>
              )}
            </dl>
            <p className="cell-details__group">{t('Evidence outside the model')}</p>
            <dl className="kv cell-details__kv">
              <dt>{t('Measured ΔPSI')}</dt>
              <dd data-testid="cell-measured">
                {detail.measured}
                {detail.hasMeasured && (
                  <>{' '}<Explain label={<span className="tag">{t('training data')}</span>}>{t('Training data of this model, not a validation.')}</Explain></>
                )}
              </dd>
              <dt>ClinVar</dt>
              <dd data-testid="cell-clinvar">
                {!detail.clinvarKnown ? lookupNotes?.clinvar ?? t('not looked up')
                  : detail.variants.length === 0 ? <span data-testid="cell-no-variant">{t('none (absence is not evidence of benign)')}</span>
                    : (
                      <>
                        {detail.variants.map((v) => (
                          <div key={v.variation_id}>
                            {v.variation_id}: {v.ref_aa}{v.protein_pos}{v.alt_aa}, {t(CLINVAR_LABEL[v.clinsig])}
                            {v.review_status ? ` (${v.review_status})` : ''}
                          </div>
                        ))}
                        {clinvarNote && <SourceNote short={clinvarShort ?? 'ClinVar'} full={clinvarNote} />}
                      </>
                    )}
              </dd>
              <dt>UniProt</dt>
              <dd data-testid="feature-detail">
                {!detail.featuresKnown ? lookupNotes?.features ?? t('not looked up')
                  : detail.features.length === 0 ? t('no feature at this position')
                    : (
                      <>
                        {detail.features.map((f, i) => <div key={`${f.kind}-${f.start_pos}-${i}`}>{describeFeature(f)}</div>)}
                        {featureNote && <SourceNote short={featureShort ?? 'UniProt'} full={featureNote} />}
                      </>
                    )}
              </dd>
            </dl>
          </>
        )}
        </div>
      </div>
      </div>
    </div>
  );
}

/** Five-pointed star centred on (cx, cy), outer radius r: the pin mark on the matrix. */
function starPath(cx: number, cy: number, r: number): string {
  const pts: string[] = [];
  for (let i = 0; i < 10; i += 1) {
    const rad = i % 2 === 0 ? r : r * 0.45;
    const a = -Math.PI / 2 + (i * Math.PI) / 5;
    pts.push(`${(cx + rad * Math.cos(a)).toFixed(2)} ${(cy + rad * Math.sin(a)).toFixed(2)}`);
  }
  return `M${pts.join('L')}Z`;
}

/** The mark of one legend key, drawn with the same classes as on the matrix. */
function LegendMark({ kind }: { kind: 'wt' | 'measured' | 'pin' | 'band' }) {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" className="heatmap">
      {kind === 'wt' && (
        <>
          <rect x="1" y="1" width="14" height="14" style={{ fill: 'url(#wt-hatch)', stroke: 'var(--border)' }} />
        </>
      )}
      {kind === 'measured' && (<><rect x="1" y="1" width="14" height="14" style={{ fill: 'var(--surface)', stroke: 'var(--border)' }} /><path className="measured-ring" d="M1 1h9l-9 9z" /></>)}
      {kind === 'pin' && (<><rect x="1" y="1" width="14" height="14" style={{ fill: 'var(--surface)', stroke: 'var(--border)' }} /><path className="pin-mark" d={starPath(8, 8, 6)} /></>)}
      {kind === 'band' && <rect x="5" y="1" width="6" height="14" rx="2" className="feature-band" />}
    </svg>
  );
}
