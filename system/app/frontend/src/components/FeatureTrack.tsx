import type { UniprotFeature } from '../api/types';
import { TILE_LENGTH } from '../api/types';
import { useT, tx } from '../i18n';
import { Explain } from './Explain';

const ROW = 28;       // the row height of the matrix, so a band lines up with its positions
const HEAD = 28;
const BAND = 14;
const GAP = 4;

/** The kinds, in the order they are stacked. A fixed order keeps a lane in the same place between tiles. */
const LANES: UniprotFeature['kind'][] = [
  'Modified residue', 'Cross-link', 'Motif', 'Region', 'Compositional bias', 'Domain',
];


/**
 * A feature that covers all 28 residues says something about the protein, not about a position in this tile
 * (plan-system 10.5). On `P04637` tile 10 every one of the five features is such a Region, and drawing them as
 * bands filled the track with five identical full-height bars that pointed at nothing.
 */
export function spansWholeTile(f: UniprotFeature): boolean {
  return f.tile_start <= 1 && f.tile_end >= TILE_LENGTH;
}

/** (features worth a band, features that are context for the whole tile). */
export function splitFeatures(features: UniprotFeature[] | undefined): {
  local: UniprotFeature[]; spanning: UniprotFeature[];
} {
  const all = features ?? [];
  return { local: all.filter((f) => !spansWholeTile(f)), spanning: all.filter(spansWholeTile) };
}

export function describeFeature(f: UniprotFeature): string {
  const where = f.tile_start === f.tile_end
    ? `position ${f.tile_start}`
    : `positions ${f.tile_start} to ${f.tile_end}`;
  const protein = f.start_pos === f.end_pos ? `${f.start_pos}` : `${f.start_pos}–${f.end_pos}`;
  return `${f.kind} at ${where} (protein ${protein})${f.note ? `: ${f.note}` : ''}`;
}

/**
 * The features at one position of the tile, for the matrix inspector and the screen-reader description.
 *
 * Features that cover the whole tile are left out: naming the same five Regions on all 28 positions is noise that
 * buries the modified residue actually at that position. They are named once, under the matrix.
 */
export function featuresAt(features: UniprotFeature[] | undefined, position: number): UniprotFeature[] {
  return (features ?? []).filter((f) => !spansWholeTile(f) && f.tile_start <= position && position <= f.tile_end);
}

/**
 * What the numbered lanes mean, plus the releases and the attribution. It is rendered under the matrix rather than
 * inside the track column: the column has to stay about as wide as its lanes, or it no longer fits beside the
 * matrix and the bands stop lining up with the positions they describe.
 */
export function FeatureLegend({ features, note, featureRelease, referenceRelease }: Props) {
  const t = useT();
  const { local, spanning } = splitFeatures(features);
  const lanes = LANES.filter((k) => local.some((f) => f.kind === k));
  if (lanes.length === 0 && spanning.length === 0) return null;
  return (
    <div className="feature-legend" data-testid="feature-legend">
      {lanes.length > 0 && (
        <ol className="feature-lane-legend" aria-label={t('UniProt feature lanes, left to right')}>
          {lanes.map((kind, i) => <li key={kind}>{i + 1} {kind}</li>)}
        </ol>
      )}
      {spanning.length > 0 && (
        <p className="muted" style={{ margin: '0.25rem 0' }} data-testid="feature-spanning">
          <Explain label={t('Whole tile:')}>{t('These features cover all 28 positions, so they are not drawn as bands.')}</Explain>{' '}
          {spanning.map((f) => `${f.kind}${f.note ? ` (${f.note})` : ''}`).join('; ')}
        </p>
      )}
      {/* 30 Nov 2026: the releases in one short line; the full statement and the attribution behind "?". */}
      <p className="muted" style={{ margin: '0.25rem 0' }}>
        <Explain label={t('UniProt {rel} on sequence {ref}', { rel: featureRelease ?? t('unknown'), ref: referenceRelease ?? t('unknown') })}>
          {t("Curated UniProt features of release {rel}, on the reference sequence of release {ref}. Coordinates are UniProt's own; nothing is realigned.", { rel: featureRelease ?? t('unknown'), ref: referenceRelease ?? t('unknown') })} {note}
        </Explain>
      </p>
    </div>
  );
}

interface Props {
  features: UniprotFeature[];
  /** Attribution and, when the source has one, its disclaimer — shown under the track as well (rule W-6). */
  note: string;
  featureRelease: string | null;
  referenceRelease: string | null;
}

/**
 * UniProt features beside the matrix, sharing its position axis (plan-system 2.4). One lane per kind, each band
 * spanning the positions the feature covers inside this tile. A table carries the same content for assistive
 * technology, as the footprint track does.
 */
export function FeatureTrack({ features }: Pick<Props, 'features'>) {
  const t = useT();
  const { local, spanning } = splitFeatures(features);
  const lanes = LANES.filter((k) => local.some((f) => f.kind === k));
  if (lanes.length === 0) return null;
  // A lane is numbered, not labelled in place: a kind name does not fit in a 14 px column, and the numbers are
  // resolved by the legend under the track. The track stays narrow enough to sit beside the matrix.
  const width = lanes.length * (BAND + GAP) + GAP;
  return (
    <figure className="feature-track" data-testid="feature-track" style={{ margin: 0 }}>
      <svg
        width={width}
        height={HEAD + TILE_LENGTH * ROW}
        role="img"
        aria-label={t('UniProt features over the {n} positions of this tile: {lanes}', { n: TILE_LENGTH, lanes: lanes.join(', ') })}
      >
        {lanes.map((kind, lane) => {
          const x = lane * (BAND + GAP);
          return (
            <g key={kind}>
              <text x={x + BAND / 2} y={HEAD - 8} textAnchor="middle" className="feature-lane-label">
                {lane + 1}
              </text>
              {local.filter((f) => f.kind === kind).map((f, i) => (
                <rect
                  key={`${kind}-${i}`}
                  className="feature-band"
                  x={x}
                  y={HEAD + (f.tile_start - 1) * ROW + 2}
                  width={BAND}
                  height={(f.tile_end - f.tile_start + 1) * ROW - 4}
                  rx={3}
                >
                  <title>{describeFeature(f)}</title>
                </rect>
              ))}
            </g>
          );
        })}
      </svg>
      <figcaption className="visually-hidden">
        {tx('UniProt features of this tile, one numbered lane per kind; the legend under the matrix names them.')}
      </figcaption>
      {/* a table ignores width/overflow, so the hiding wrapper must be a block */}
      <div className="visually-hidden">
        <table>
          <caption>{t('UniProt features overlapping this tile')}</caption>
          <thead>
            <tr>
              <th scope="col">{t('Kind')}</th>
              <th scope="col">{t('Positions in the tile')}</th>
              <th scope="col">{t('Positions in the protein')}</th>
              <th scope="col">{t('Note')}</th>
              <th scope="col">{t('Evidence')}</th>
            </tr>
          </thead>
          <tbody>
            {[...local, ...spanning].map((f, i) => (
              <tr key={`${f.kind}-${f.start_pos}-${i}`}>
                <td>{f.kind}</td>
                <td>{f.tile_start === f.tile_end ? f.tile_start : `${f.tile_start}–${f.tile_end}`}</td>
                <td>{f.start_pos === f.end_pos ? f.start_pos : `${f.start_pos}–${f.end_pos}`}</td>
                <td>{f.note ?? '—'}</td>
                <td>{f.evidence ?? '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </figure>
  );
}
