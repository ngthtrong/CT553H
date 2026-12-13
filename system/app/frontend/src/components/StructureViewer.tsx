import { useEffect, useMemo, useRef, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../api/client';
import type { Cell, StructureInfo, TileInfo } from '../api/types';
import { OUTSIDE_TILE_GREY, probabilityColor, rawScoreColor, spreadColor } from '../lib/colors';
import { footprint } from '../lib/footprint';
import { ErrorBanner } from './ErrorBanner';
import { Explain } from './Explain';
import type { ScaleMode } from './ScaleToggle';
import { msg, useT } from '../i18n';

/** AlphaFold's own confidence bands. Below 70 a region is not reliable, which the caption states in words. */
const PLDDT_BANDS: [number, string, string][] = [
  [90, '#0053d6', msg('very high (90+)')],
  [70, '#65cbf3', msg('confident (70–90)')],
  [50, '#ffdb13', msg('low (50–70)')],
  [0, '#ff7d45', msg('very low (<50)')],
];

export function plddtColor(b: number): string {
  for (const [min, colour] of PLDDT_BANDS) if (b >= min) return colour;
  return PLDDT_BANDS[PLDDT_BANDS.length - 1]![1];
}

export type StructureColouring = 'footprint' | 'plddt';

/**
 * The scale the model is painted with: the matrix's own scale and limit for the same mode, so a residue and the
 * matrix rows above it never disagree. Seed spread takes the monochrome ramp, never PuOr (evidence rule: four
 * quantities, four scale families). `ticks` are the three numbers printed under the colour bar.
 */
export function structureScale(cells: Cell[], mode: ScaleMode): { colour: (v: number) => string; ticks: [number, number, number] } {
  if (mode === 'prob') return { colour: probabilityColor, ticks: [0, 0.5, 1] };
  if (mode === 'spread') {
    const limit = Math.max(0, ...cells.map((c) => c.score_seed_sd ?? 0));
    return { colour: (v) => spreadColor(v, limit), ticks: [0, limit / 2, limit] };
  }
  const limit = Math.max(0, ...cells.map((c) => Math.abs(c.score_dpsi_raw)));
  return { colour: (v) => rawScoreColor(v, limit), ticks: [-limit, 0, limit] };
}

/**
 * The colour of every residue of the protein: the footprint value inside the tile, a flat grey outside it.
 * Exported so a test can assert the colours against the same numbers the matrix shows (VIZ-05) without a browser.
 */
export function residueColors(
  cells: Cell[], tile: TileInfo, mode: ScaleMode,
): Map<number, string> {
  const out = new Map<number, string>();
  const start = tile.start_pos;
  if (typeof start !== 'number') return out;
  const { colour } = structureScale(cells, mode);
  for (const r of footprint(cells, tile.sequence, mode)) out.set(start + r.position - 1, colour(r.mean));
  return out;
}

interface Props {
  uniprotId: string;
  tile: TileInfo;
  cells: Cell[];
  mode: ScaleMode;
  /** 1-based position inside the tile, or null. Selecting a residue in the viewer reports one back. */
  selectedPosition: number | null;
  onSelectPosition: (position: number) => void;
}

/**
 * The predicted structure beside the matrix (plan-system 2.5). The model is AlphaFold's; the colours are this
 * application's footprint, so the two always say the same thing about a position.
 *
 * Nothing is requested until the reader opens the section, and nothing is fetched from anywhere but this service:
 * the model file is served by the local API (VIZ-06).
 */
export function StructureViewer({ uniprotId, tile, cells, mode, selectedPosition, onSelectPosition }: Props) {
  const t = useT();
  const [open, setOpen] = useState(false);
  const [colouring, setColouring] = useState<StructureColouring>('footprint');
  const host = useRef<HTMLDivElement | null>(null);
  // `any`: 3Dmol ships no type for its viewer object, and we only use documented methods.
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const viewer = useRef<any>(null);
  const [viewerError, setViewerError] = useState<string | null>(null);
  // A ref does not re-render, so the styling effect would run once with no viewer and never again. This state is
  // what tells it the model is in place.
  const [ready, setReady] = useState(false);

  const infoQ = useQuery({
    queryKey: ['structure', uniprotId],
    queryFn: ({ signal }) => api.getStructure(uniprotId, signal),
    enabled: open,
    retry: false,
    staleTime: 300_000,
  });
  const fileQ = useQuery({
    queryKey: ['structure-file', uniprotId],
    queryFn: ({ signal }) => api.getStructureFile(uniprotId, signal),
    enabled: open && infoQ.data?.state === 'available',
    retry: false,
    staleTime: 300_000,
  });

  const colors = useMemo(() => residueColors(cells, tile, mode), [cells, tile, mode]);
  // Evidence rule 1: a scale is shown with its legend and its limit. The bar is built from the same function as the
  // residues, from the lowest tick to the highest.
  const scale = useMemo(() => structureScale(cells, mode), [cells, mode]);
  const [lo, , hi] = scale.ticks;
  const stops = Array.from({ length: 11 }, (_, i) => scale.colour(lo + ((hi - lo) * i) / 10));
  const tick = (v: number) => (mode === 'prob' ? String(v) : v.toFixed(2));
  const start = tile.start_pos ?? 0;
  const end = tile.end_pos ?? 0;
  const tileResidues = useMemo(
    () => Array.from({ length: Math.max(0, end - start + 1) }, (_, i) => start + i), [start, end]);

  useEffect(() => {
    if (!open || !fileQ.data || !host.current) return;
    let cancelled = false;
    const element = host.current;
    // Loaded only when the reader asks for it: the library is the largest dependency of this application and a
    // result page must not pay for it.
    void (async () => {
      try {
        const mol = await import('3dmol');
        if (cancelled) return;
        const v = mol.createViewer(element, { backgroundAlpha: 0 });
        viewer.current = v;
        v.addModel(fileQ.data, 'cif');
        v.setStyle({}, { cartoon: { color: OUTSIDE_TILE_GREY } });
        v.render();
        if (!cancelled) setReady(true);
      } catch (e) {
        if (!cancelled) setViewerError(e instanceof Error ? e.message : String(e));
      }
    })();
    return () => {
      cancelled = true;
      setReady(false);
      try {
        viewer.current?.clear?.();
      } catch { /* the viewer is being torn down with the page */ }
      viewer.current = null;
    };
  }, [open, fileQ.data]);

  // Colours are applied separately from loading, so switching the scale or the colouring never refetches the model.
  useEffect(() => {
    const v = viewer.current;
    if (!v || !ready) return;
    try {
      // One `colorfunc` rather than a selection per residue: 3Dmol calls it with each atom, so the colour of a
      // residue is decided by the same lookup the matrix uses, and nothing depends on a selection spelling.
      if (colouring === 'plddt') {
        v.setStyle({}, { cartoon: { colorfunc: (atom: { b?: number }) => plddtColor(atom?.b ?? 0) } });
      } else {
        v.setStyle({}, {
          cartoon: { colorfunc: (atom: { resi?: number }) => colors.get(atom?.resi ?? -1) ?? OUTSIDE_TILE_GREY },
        });
      }
      if (selectedPosition !== null) {
        v.addStyle({ resi: start + selectedPosition - 1 }, { stick: { radius: 0.25 }, cartoon: { color: 'black' } });
      }
      v.render();
    } catch (e) {
      setViewerError(e instanceof Error ? e.message : String(e));
    }
  }, [ready, colors, colouring, selectedPosition, start]);

  // Framing is its own effect, and deliberately does **not** depend on the colouring or the selection: re-running
  // `zoomTo` when the reader picks a cell would throw away the camera they had set.
  useEffect(() => {
    const v = viewer.current;
    if (!v || !ready) return;
    try {
      // Frame the tile, not the whole protein: on a 2 000-residue chain the 28 residues in question would be a
      // speck. The residues are listed one by one rather than as a `622-649` string, so the selection cannot
      // silently match nothing and leave the view framing the whole model. `resize` first, because the canvas is
      // laid out after the viewer was created.
      v.resize();
      v.zoomTo({ resi: tileResidues });
      v.zoom(0.45);                       // a little context around the tile; below 1 widens the view in 3Dmol
      v.render();
    } catch { /* framing is a convenience; a model that cannot be framed is still shown */ }
  }, [ready, tileResidues]);

  // Clicking a residue of the tile selects the same position in the matrix.
  useEffect(() => {
    const v = viewer.current;
    if (!v || !ready) return;
    try {
      v.setClickable({ resi: tileResidues }, true, (atom: { resi?: number }) => {
        const resi = atom?.resi;
        if (typeof resi === 'number' && resi >= start && resi <= end) onSelectPosition(resi - start + 1);
      });
      v.render();
    } catch { /* clicking is a convenience; a viewer that cannot bind it still shows the model */ }
  }, [ready, start, end, tileResidues, onSelectPosition]);

  const info: StructureInfo | undefined = infoQ.data;
  const canvasLabel = colouring === 'plddt'
    ? msg('Predicted structure of {acc}, residues {start} to {end} coloured by AlphaFold confidence. The table below the matrix carries the same values.')
    : msg('Predicted structure of {acc}, residues {start} to {end} coloured by the footprint of this tile. The table below the matrix carries the same values.');
  return (
    <section aria-labelledby="structure-heading" className="secondary-panel" data-testid="structure-section">
      <h2 id="structure-heading">{t('Predicted structure')}</h2>
      <button type="button" aria-expanded={open} onClick={() => setOpen((o) => !o)} data-testid="structure-toggle">
        {open ? t('Hide the predicted structure') : t('Show the predicted structure')}
      </button>
      <p className="muted" style={{ margin: 'var(--space-2) 0' }}>
        <Explain testId="structure-explain" label={t('Predicted model; below pLDDT 70 not reliable')}>
          {t('A model predicted by AlphaFold, not an experimental structure; a region with pLDDT below 70 is not reliable. Nothing is requested until this section is opened.')}
        </Explain>
      </p>

      {open && infoQ.isError && <ErrorBanner error={infoQ.error} onRetry={() => void infoQ.refetch()} />}
      {open && info && info.state !== 'available' && (
        <p className="muted" data-testid="structure-state">{t(info.reason ?? '')}</p>
      )}
      {open && fileQ.isError && <ErrorBanner error={fileQ.error} onRetry={() => void fileQ.refetch()} />}
      {viewerError && (
        <p className="banner warn" role="status" data-testid="structure-viewer-error">
          {t('The 3D viewer could not start in this browser: {err}. The matrix above is unaffected.', { err: viewerError })}
        </p>
      )}

      {open && info?.state === 'available' && (
        <>
          <div className="row" role="group" aria-label={t('Residue colouring of the model')}>
            <label>
              <input
                type="radio"
                name="structure-colouring"
                checked={colouring === 'footprint'}
                onChange={() => setColouring('footprint')}
              />{' '}
              {t('Colour by footprint')}
            </label>
            <label>
              <input
                type="radio"
                name="structure-colouring"
                checked={colouring === 'plddt'}
                onChange={() => setColouring('plddt')}
              />{' '}
              {t('Colour by pLDDT')}
            </label>
          </div>
          <div
            ref={host}
            className="structure-canvas"
            data-testid="structure-canvas"
            role="img"
            aria-label={t(canvasLabel, { acc: uniprotId, start, end })}
          />
          {colouring === 'plddt' && (
             <ul className="legend" aria-label={t('AlphaFold confidence bands')} style={{ listStyle: 'none', padding: 0 }}>
              {PLDDT_BANDS.map(([, colour, label]) => (
                <li key={label}>
                  <span className="plddt-swatch" style={{ background: colour }} aria-hidden="true" /> {t(label)}
                </li>
              ))}
            </ul>
          )}
          {colouring === 'footprint' && (
            <div className="structure-scale" data-testid="structure-scale">
              <div
                className="colorbar"
                style={{ background: `linear-gradient(90deg, ${stops.join(', ')})` }}
                role="img"
                aria-label={mode === 'prob' ? t('Colour bar from probability 0 on the left to 1 on the right')
                  : mode === 'spread' ? t('Colour bar of the seed spread from 0 on the left to {max} on the right', { max: hi.toFixed(2) })
                    : t('Colour bar of the raw score from negative (orange) through 0 to positive (purple)')}
              />
              <div className="colorbar__ticks muted" aria-hidden="true">
                {scale.ticks.map((v, i) => <span key={i}>{tick(v)}</span>)}
              </div>
              <p className="muted">{t('Each residue takes the mean over its substitutions, on the scale and limit of the matrix.')}</p>
            </div>
          )}
          <p className="muted" data-testid="structure-provenance">
            <Explain
              testId="structure-provenance-explain"
              label={`${info.entry_id} · ${t('Mean pLDDT {p}', { p: info.global_plddt?.toFixed(1) ?? '' })}`}
            >
              {info.entry_id} (AlphaFold v{info.alphafold_version}
              {info.model_created ? `, ${t('model of {date}', { date: info.model_created.slice(0, 10) })}` : ''}),{' '}
              {t('checked against the reference sequence of release {rel}. Mean pLDDT {p} of 100.', { rel: info.reference_release ?? '', p: info.global_plddt?.toFixed(1) ?? '' })}{' '}
              {colouring === 'plddt'
                ? t('The whole model is coloured by AlphaFold’s own confidence; below 70 it is not reliable.')
                : t('Residues outside this tile are grey.')}{' '}
              {info.provenance.data_sources.map((s) => s.attribution_text).join(' ')}
            </Explain>
          </p>
        </>
      )}
    </section>
  );
}
