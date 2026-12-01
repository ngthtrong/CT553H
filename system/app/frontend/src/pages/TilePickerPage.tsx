import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../api/client';
import { ErrorBanner } from '../components/ErrorBanner';
import { useSlowModelConfirm } from '../components/ModelSelect';
import { ProvenanceFooter } from '../components/ProvenanceFooter';
import { DomainLegend, TileMap, tileDescription } from '../components/TileMap';
import { useDocumentTitle } from '../lib/hooks';
import { modelQuery, resolveModel, useModelParam, useModels } from '../lib/models';
import { STATUS } from '../lib/domain';
import { fmtPsi } from '../lib/format';
import type { TileSummary } from '../api/types';
import { useT } from '../i18n';

export function TilePickerPage() {
  const { acc = '' } = useParams();
  const navigate = useNavigate();
  const [selected, setSelected] = useState<number | null>(null);
  const [list, setList] = useState(false);
  const [modelId] = useModelParam();
  const models = useModels();
  const slow = useSlowModelConfirm(resolveModel(models.data?.items, modelId));
  const t = useT();
  useDocumentTitle(t('Tiles of {acc}', { acc }));

  const q = useQuery({
    queryKey: ['tiles', acc],
    queryFn: ({ signal }) => api.listTiles(acc, signal),
    retry: false,
    staleTime: 300_000,
  });

  if (q.isPending) return <p aria-live="polite">{t('Loading tiles of {acc}…', { acc })}</p>;
  if (q.isError) {
    return (
      <>
        <h1>{t('Tiles of {acc}', { acc })}</h1>
        <ErrorBanner error={q.error} onRetry={() => void q.refetch()} />
        <p>
          <Link to="/">{t('Back to the input page')}</Link>
        </p>
      </>
    );
  }

  const { protein, tiles, provenance } = q.data;
  const tile: TileSummary | undefined = tiles.find((x) => x.tile_index === selected);

  return (
    <>
      <h1>
        {protein.gene_symbol ?? protein.uniprot_id} ({protein.uniprot_id})
      </h1>
      <p className="muted">
        {protein.protein_name ? `${protein.protein_name} · ` : ''}
        {t('{n} residues', { n: protein.length.toLocaleString('en-US') })} · {t('{n} tiles', { n: protein.n_tiles })}
      </p>

      <h2>{t('Tile map')}</h2>
      <p className="muted">{t('One box per tile, left to right = N to C terminus. Use the arrow keys to move and Space or Enter to choose.')}</p>
      <div className="row">
        <button type="button" onClick={() => setList((v) => !v)} aria-pressed={list}>
          {list ? t('Show the tile map') : t('Show a list of tiles')}
        </button>
      </div>
      {list ? (
        <div className="table-wrap" tabIndex={0} role="region" aria-label={t('List of tiles')}>
          <table className="data">
            <caption className="visually-hidden">{t('Tiles of the protein')}</caption>
            <thead>
              <tr>
                <th scope="col">{t('Tile')}</th>
                <th scope="col">{t('Residues')}</th>
                <th scope="col">{t('Domain status')}</th>
                <th scope="col" className="num">{t('Tile PSI')}</th>
                <th scope="col">{t('Choose')}</th>
              </tr>
            </thead>
            <tbody>
              {tiles.map((x) => (
                <tr key={x.tile_index} aria-current={selected === x.tile_index ? 'true' : undefined}>
                  <td>{x.tile_index}</td>
                  <td>{x.start_pos}–{x.end_pos}</td>
                  <td>{t(STATUS[x.domain_status].label)}{x.scorable ? '' : ` · ${t('cannot be scored')}`}</td>
                  <td className="num">{fmtPsi(x.psi_wt_measured)}</td>
                  <td>
                    <button type="button" disabled={!x.scorable} aria-label={t('Choose {tile}', { tile: tileDescription(x) })} onClick={() => setSelected(x.tile_index)}>
                      {t('Choose')}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <TileMap tiles={tiles} selected={selected} onSelect={setSelected} />
      )}
      <DomainLegend />

      <section aria-live="polite" className="card" aria-label={t('Selected tile')}>
        {tile ? (
          <>
            <h2 style={{ marginTop: 0 }}>
              {t('Selected: tile {n} (residues {start}–{end})', { n: tile.tile_index, start: tile.start_pos, end: tile.end_pos })}
            </h2>
            <p className="seq" translate="no">{tile.sequence}</p>
            <p>
              {t('Status:')} <strong>{t(STATUS[tile.domain_status].label)}</strong>
              {tile.psi_wt_measured !== null && tile.psi_wt_measured !== undefined && <> ({t('measured tile PSI {psi}', { psi: fmtPsi(tile.psi_wt_measured) })})</>}
            </p>
            {tile.domain_status === 'measured_out_of_domain' && (
              <div className="banner warn" role="note">
                <span className="label">{t('Warning')}</span>{' '}
                {t('This tile is measured to be outside the domain of the model. The next page will ask before scoring it.')}
              </div>
            )}
          </>
        ) : (
          <p className="muted">{t('No tile selected yet. Tiles that cannot be scored are disabled.')}</p>
        )}
        <button
          type="button"
          className="primary"
          disabled={!tile}
          onClick={() => tile && slow.run(1, () => navigate(`/result/uniprot/${protein.uniprot_id}/${tile.tile_index}${modelQuery(modelId)}`))}
        >
          {t('Predict this tile')}
        </button>
        {slow.dialog}
      </section>
      <ProvenanceFooter provenance={provenance} />
    </>
  );
}

