import { useCallback, useMemo, useState, type ReactNode } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../api/client';
import { isStoredTile } from '../api/types';
import type { Cell, ClinvarVariant, MeasuredCell, PredictionResult, TileRequest, UniprotFeature } from '../api/types';
import { effectiveWarnings, isOverridden, unshowableReason } from '../lib/domain';
import { useMediaQuery } from '../lib/hooks';
import { ErrorBanner } from './ErrorBanner';
import { EvidenceStrip } from './EvidenceStrip';
import { ExportMenu } from './ExportMenu';
import { FeatureTrack } from './FeatureTrack';
import { FootprintTrack } from './FootprintTrack';
import { GlossaryBar } from './Term';
import { useShortcuts } from '../lib/shortcuts';
import { loadView, saveView, usePinned, viewKey } from '../lib/viewState';
import { hasSeedSpread } from '../lib/footprint';
import { Heatmap, cellKey } from './Heatmap';
import { LayerToggles, type LayerState } from './LayerToggles';
import { MatrixTable } from './MatrixTable';
import { PriorityPanel } from './PriorityPanel';
import { ProvenanceFooter } from './ProvenanceFooter';
import { RankTable, type RankFilter } from './RankTable';
import { ScaleToggle, type ScaleMode } from './ScaleToggle';
import { StructureViewer } from './StructureViewer';

const CLINVAR_FALLBACK_ATTRIBUTION = 'ClinVar variants come from NCBI ClinVar.';
const CLINVAR_FALLBACK_DISCLAIMER = 'For research use only; not for diagnosis.';
const FEATURE_FALLBACK_ATTRIBUTION = 'Sequence features come from UniProtKB/Swiss-Prot (CC BY 4.0).';
/** Why the feature layer shows nothing, in the words the reader needs (plan-system 2.4, FR-65). */
const FEATURE_STATE_TEXT: Record<string, string> = {
  no_match: 'This protein is comparable between the two UniProt releases and the loaded release annotates no '
    + 'feature of these kinds in this tile. That is not evidence that the residues carry no modification.',
  sequence_not_comparable: 'No features are shown: the sequence of this protein differs between the reference '
    + 'release served here and the release the features were curated on, so no coordinate can be carried over. '
    + 'Nothing was realigned.',
  mapping_unavailable: 'Features are available only for a tile chosen from a protein, not for a typed sequence.',
  source_unavailable: 'UniProt features are not loaded in this deployment.',
};

interface Props {
  result: PredictionResult;
  /** Request that produced the result; null on a shared page. */
  request: TileRequest | null;
  shared?: { runId: string; token: string };
  /** A saved analysis: overlays come from its snapshot, never from today's reference tables (A-6). */
  saved?: { analysisId: string; annotations: SnapshotAnnotations };
  /** Buttons shown after the warnings, for example "Save to project" or "Run again". */
  actions?: ReactNode;
}

export interface SnapshotAnnotations {
  clinvar?: { state?: string; variants?: ClinvarVariant[]; clinvar_file_date?: string; sources?: { attribution_text: string; disclaimer_text?: string | null }[] };
  measured?: { state?: string; cells?: MeasuredCell[] };
  /** plan-system 2.4: the UniProt feature overlay frozen with the analysis (A-6, FR-66). */
  features?: {
    state?: string;
    features?: UniprotFeature[];
    feature_release?: string | null;
    reference_release?: string | null;
    reason?: string | null;
    sources?: { attribution_text: string; disclaimer_text?: string | null }[];
  };
}

/**
 * Everything below the page title of a result, in reading order (ui-design §3.3):
 * domain banner, warnings, evidence label, controls, heatmap, ranking, actions, provenance.
 */
export function ResultView({ result, request, shared, saved, actions }: Props) {
  const reason = unshowableReason(result);
  const narrow = useMediaQuery('(max-width: 767px)');
  const [mode, setMode] = useState<ScaleMode>('prob');
  const [view, setView] = useState<'heatmap' | 'table' | null>(null);
  const [layers, setLayers] = useState<LayerState>({ measured: false, clinvar: false, features: false });
  const [selectedKey, setSelectedKey] = useState<string | null>(null);
  const [selectedFrom, setSelectedFrom] = useState<'matrix' | 'table'>('table');
  // plan-system 5.2: display choices remembered per saved analysis or reference tile (ids only), not for typed input
  const persistKey = viewKey({ analysisId: saved?.analysisId, uniprotId: result.tile?.uniprot_id, tileIndex: result.tile?.tile_index });
  const [filter, setFilterState] = useState<RankFilter>(() => loadView(persistKey).filter ?? { position: null, aa: null });
  const setFilter = (f: RankFilter) => { setFilterState(f); saveView(persistKey, { filter: f }); };
  const [pinned, togglePin] = usePinned(persistKey);

  // Overlays exist only for tiles addressed by accession; a stored tile is read from the tile in the result for shared runs.
  const stored = useMemo(() => {
    if (request && isStoredTile(request)) return { acc: request.uniprot_id, n: request.tile_index };
    const t = result.tile;
    return t?.uniprot_id && t.tile_index ? { acc: t.uniprot_id, n: t.tile_index } : null;
  }, [request, result.tile]);

  const measuredQ = useQuery({
    queryKey: ['measured', stored?.acc, stored?.n],
    queryFn: ({ signal }) => api.getMeasured(stored!.acc, stored!.n, signal),
    enabled: layers.measured && stored !== null && !saved,
    retry: false,
    staleTime: 300_000,
  });
  const clinvarQ = useQuery({
    queryKey: ['clinvar', stored?.acc, stored?.n],
    queryFn: ({ signal }) => api.getClinvar(stored!.acc, stored!.n, signal),
    enabled: layers.clinvar && stored !== null && !saved,
    retry: false,
    staleTime: 300_000,
  });
  const featuresQ = useQuery({
    queryKey: ['tile-features', stored?.acc, stored?.n],
    queryFn: ({ signal }) => api.getTileFeatures(stored!.acc, stored!.n, signal),
    enabled: layers.features && stored !== null && !saved,
    retry: false,
    staleTime: 300_000,
  });
  const sourcesQ = useQuery({ queryKey: ['sources'], queryFn: ({ signal }) => api.listSources(signal), retry: false, staleTime: 300_000 });

  const hasSpreadEarly = hasSeedSpread(result.cells);
  const shortcuts = useMemo(() => ({
    v: () => setMode((m) => (m === 'prob' ? 'raw' : m === 'raw' && hasSpreadEarly ? 'spread' : 'prob')),
    t: () => setView((v) => ((v ?? (narrow ? 'table' : 'heatmap')) === 'table' ? 'heatmap' : 'table')),
  }), [hasSpreadEarly, narrow]);
  useShortcuts(shortcuts);
  // Stable: the viewer binds it to every residue of the tile, and a new function each render would rebind and
  // redraw the model on every selection.
  const selectResiduePosition = useCallback((position: number) => {
    const best = result.cells
      .filter((c) => c.position === position)
      .sort((a, b) => a.rank_in_tile - b.rank_in_tile)[0];
    if (best) {
      setSelectedKey(cellKey(best.position, best.mut_aa));
      setSelectedFrom('matrix');
    }
  }, [result.cells]);

  if (reason) {
    // Rule: never show a score without the domain status and the model version.
    return (
      <div className="banner danger" role="alert" data-testid="unshowable">
        <span className="label">Not shown</span>{' '}
        The scores are not shown because the response is incomplete: {reason}
      </div>
    );
  }

  const prov = result.provenance;
  const ev = prov.event_definition;   // the leaf components format it for display (lib/labels.ts)
  const warnings = effectiveWarnings(result);
  const clinvarSource = sourcesQ.data?.items.find((s) => /clinvar/i.test(`${s.source_id} ${s.name}`));
  const clinvarAttribution = clinvarSource?.attribution_text ?? CLINVAR_FALLBACK_ATTRIBUTION;
  const clinvarDisclaimer = clinvarSource?.disclaimer_text ?? clinvarQ.data?.provenance.disclaimers.at(-1) ?? CLINVAR_FALLBACK_DISCLAIMER;
  const featureSource = sourcesQ.data?.items.find((s) => /uniprot-features/i.test(s.source_id));
  const featureAttribution = featureSource?.attribution_text
    ?? saved?.annotations.features?.sources?.[0]?.attribution_text
    ?? FEATURE_FALLBACK_ATTRIBUTION;

  const snapMeasured = saved?.annotations.measured?.cells;
  const snapClinvar = saved?.annotations.clinvar?.variants;
  const snapFeatures = saved?.annotations.features?.features;
  const measured = layers.measured ? (saved ? snapMeasured : measuredQ.data?.cells) : undefined;
  const clinvar = layers.clinvar ? (saved ? snapClinvar : clinvarQ.data?.variants) : undefined;
  // 10.3: what the inspector may report, whichever toggles are on. A saved analysis always has it; a live one has
  // it once the layer has been fetched. Undefined means "never fetched", and the card says so rather than
  // implying the residue carries nothing. No request is made for it.
  const knownClinvar = saved ? snapClinvar : clinvarQ.data?.variants;
  const featureOverlay = saved
    ? { state: saved.annotations.features?.state, features: snapFeatures ?? [],
        feature_release: saved.annotations.features?.feature_release ?? null,
        reference_release: saved.annotations.features?.reference_release ?? null }
    : featuresQ.data;
  const features = layers.features ? featureOverlay?.features : undefined;
  const knownFeatures = featureOverlay?.features;
  // Nothing to draw is not the same as nothing to say: the state explains which of the four cases this is.
  const featureStateText = layers.features && featureOverlay && (featureOverlay.features?.length ?? 0) === 0
    ? FEATURE_STATE_TEXT[featureOverlay.state ?? ''] ?? null
    : null;
  const unavailableReason = stored === null ? 'they are available only for a tile chosen from a protein, not for a typed sequence.' : null;
  const effectiveView = view ?? (narrow ? 'table' : 'heatmap');
  const nTop = result.cells.filter((c) => c.top10pct_in_tile).length;
  const spread = hasSeedSpread(result.cells);
  const shownMode: ScaleMode = mode === 'spread' && !spread ? 'prob' : mode;

  function select(c: Cell, from: 'matrix' | 'table' = 'table') {
    setSelectedKey(cellKey(c.position, c.mut_aa));
    setSelectedFrom(from);
  }


  return (
    <>
      {/* Reading order: domain, warnings, evidence, then the controls and the numbers. */}
      <EvidenceStrip domain={result.domain} warnings={warnings} overridden={isOverridden(result)} provenance={prov} />
      {actions && <div className="row secondary-panel" style={{ margin: 'var(--space-3) 0' }}>{actions}</div>}

      <p className="visually-hidden" role="status" aria-live="polite">
        Scored {result.cells.length} substitutions with model {prov.model_id}. {nTop} are in the top 10 percent.
      </p>

      <section aria-labelledby="matrix-heading">
        <h2 id="matrix-heading">Effect matrix</h2>
        <GlossaryBar />
        <div className="matrix-toolbar">
        <div className="row">
          <ScaleToggle mode={shownMode} onChange={setMode} eventDefinition={ev} hasSpread={spread} />
          <button type="button" aria-pressed={effectiveView === 'table'} onClick={() => setView(effectiveView === 'table' ? 'heatmap' : 'table')}>
            {effectiveView === 'table' ? 'Show the heatmap' : 'Show as a table'}
          </button>
        </div>
        <LayerToggles
          state={layers}
          onChange={setLayers}
          unavailableReason={unavailableReason}
          clinvarAttribution={clinvarAttribution}
          clinvarDisclaimer={clinvarDisclaimer}
          featureAttribution={featureAttribution}
        />
        </div>
        {layers.measured && measuredQ.isError && <ErrorBanner error={measuredQ.error} onRetry={() => void measuredQ.refetch()} />}
        {layers.clinvar && clinvarQ.isError && <ErrorBanner error={clinvarQ.error} onRetry={() => void clinvarQ.refetch()} />}
        {layers.measured && measuredQ.isSuccess && measuredQ.data.cells.length === 0 && <p className="muted">No measured data for this tile.</p>}
        {layers.measured && measuredQ.isSuccess && measuredQ.data.cells.length > 0 && (
          <p className="muted">Measured values are part of the training data of this model; they are not a validation.</p>
        )}
        {layers.clinvar && clinvarQ.isSuccess && clinvarQ.data.variants.length === 0 && <p className="muted">No ClinVar missense variant in this tile.</p>}
        {layers.features && featuresQ.isError && <ErrorBanner error={featuresQ.error} onRetry={() => void featuresQ.refetch()} />}
        {featureStateText && <p className="muted" data-testid="feature-state">{featureStateText}</p>}

        {saved && (layers.clinvar || layers.measured || layers.features) && (
          <p className="muted">Overlays come from the snapshot saved with this analysis{saved.annotations.clinvar?.clinvar_file_date ? ` (ClinVar file ${saved.annotations.clinvar.clinvar_file_date})` : ''}.</p>
        )}
        <div className="matrix-with-track">
        {effectiveView === 'heatmap' ? (
          <Heatmap
            cells={result.cells}
            tile={result.tile}
            mode={shownMode}
            eventDefinition={ev}
            measured={measured}
            clinvar={clinvar}
            clinvarNote={`${clinvarAttribution} ${clinvarDisclaimer}`}
            features={features}
            featureNote={featureAttribution}
            featureRelease={featureOverlay?.feature_release ?? null}
            referenceRelease={featureOverlay?.reference_release ?? null}
            knownClinvar={knownClinvar}
            knownFeatures={knownFeatures}
            proteinStart={result.tile.start_pos ?? null}
            selectedKey={selectedKey}
            onSelect={(c) => select(c, 'matrix')}
            pinned={pinned}
            onTogglePin={togglePin}
            track={(
              <div className="hm-track-group">
                <FootprintTrack cells={result.cells} sequence={result.tile.sequence} mode={shownMode} eventDefinition={ev} />
                {features && features.length > 0 && <FeatureTrack features={features} />}
              </div>
            )}
          />
        ) : (
          <>
            <MatrixTable cells={result.cells} tile={result.tile} mode={shownMode} eventDefinition={ev} />
            <FootprintTrack cells={result.cells} sequence={result.tile.sequence} mode={shownMode} eventDefinition={ev} />
          </>
        )}
        </div>
      </section>

      {/* plan-system 2.5: the predicted structure, for a tile addressed by accession. It asks for nothing until
          the reader opens it, and it reads the same footprint numbers the matrix does. */}
      {stored && (
        <StructureViewer
          uniprotId={stored.acc}
          tile={result.tile}
          cells={result.cells}
          mode={shownMode}
          selectedPosition={selectedKey ? Number(selectedKey.split(':')[0]) : null}
          onSelectPosition={selectResiduePosition}
        />
      )}

      <div className="secondary-panel">
        <PriorityPanel cells={result.cells} eventDefinition={ev} />
        <RankTable
          cells={result.cells}
          eventDefinition={ev}
          filter={filter}
          onFilter={setFilter}
          selectedKey={selectedKey}
          onSelect={select}
          pinned={pinned}
          onTogglePin={togglePin}
          scrollToSelected={selectedFrom === 'table'}
          persistKey={persistKey}
        />
      </div>

      <div className="secondary-panel"><ExportMenu request={request} shared={shared} saved={saved ? { analysisId: saved.analysisId } : undefined} provenance={prov} /></div>
      <ProvenanceFooter provenance={prov} clinvarFileDate={saved?.annotations.clinvar?.clinvar_file_date ?? clinvarQ.data?.clinvar_file_date ?? null} />
    </>
  );
}
