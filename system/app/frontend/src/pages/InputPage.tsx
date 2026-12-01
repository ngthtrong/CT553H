import { useRef, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { PeptideBatchForm, WholeProteinForm } from '../components/BatchInput';
import { Term } from '../components/Term';
import { ModelSelect, useSlowModelConfirm } from '../components/ModelSelect';
import { ProteinSearch } from '../components/ProteinSearch';
import { SequenceInput } from '../components/SequenceInput';
import { useDocumentTitle } from '../lib/hooks';
import { modelQuery, resolveModel, useModelParam, useModels } from '../lib/models';
import { checkSequence } from '../lib/validate';
import { requestStore } from '../state/requestStore';
import { msg, useT } from '../i18n';

type Tab = 'paste' | 'protein';
const TAB_KEY = 'df-input-tab';

function lastTab(): Tab {
  try {
    return window.sessionStorage.getItem(TAB_KEY) === 'protein' ? 'protein' : 'paste';
  } catch {
    return 'paste';
  }
}

type Mode = 'single' | 'batch' | 'protein';
const MODES: { id: Mode; label: string; hint: string }[] = [
  { id: 'single', label: msg('Single peptide'), hint: msg('One 28-residue tile; a quick preview, saved only on request.') },
  { id: 'batch', label: msg('Peptide batch'), hint: msg('Up to 100 peptides as a durable job in a project.') },
  { id: 'protein', label: msg('Whole protein'), hint: msg('Every full 28-residue window of one protein, as a job.') },
];

/** Screen 9.3, New analysis (UC-01, UC-08): single tile, peptide batch or whole protein. */
export function InputPage() {
  const t = useT();
  useDocumentTitle(t('New analysis'));
  const [params, setParams] = useSearchParams();
  const mode: Mode = params.get('mode') === 'batch' ? 'batch' : params.get('mode') === 'protein' ? 'protein' : 'single';
  const project = params.get('project') ?? '';
  const [modelId, setModelId] = useModelParam();
  return (
    <>
      <h1>{t('New analysis')}</h1>
      <fieldset className="mode-picker">
        <legend className="visually-hidden">{t('Analysis type')}</legend>
        {MODES.map((m) => (
          <label key={m.id} className={`mode-option${mode === m.id ? ' is-active' : ''}`}>
            <input
              type="radio"
              name="analysis-mode"
              checked={mode === m.id}
              onChange={() => {
                const next = new URLSearchParams(params);
                if (m.id === 'single') next.delete('mode');
                else next.set('mode', m.id);
                setParams(next, { replace: true });
              }}
            />
            <strong>{t(m.label)}</strong>
            <span className="muted mode-option__hint">{t(m.hint)}</span>
          </label>
        ))}
      </fieldset>
      <ModelSelect value={modelId} onChange={setModelId} />
      {mode === 'single' && <SingleInput modelId={modelId} />}
      {mode === 'batch' && <PeptideBatchForm initialProject={project} modelId={modelId} />}
      {mode === 'protein' && <WholeProteinForm initialProject={project} modelId={modelId} />}
    </>
  );
}

function SingleInput({ modelId }: { modelId: string | undefined }) {
  const navigate = useNavigate();
  const t = useT();
  const [tab, setTabState] = useState<Tab>(lastTab);
  const [seq, setSeq] = useState('');
  const [blocked, setBlocked] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  // Only the name of the tab is remembered for the session, never the sequence (ui-design §3.1).
  function setTab(next: Tab) {
    setTabState(next);
    try {
      window.sessionStorage.setItem(TAB_KEY, next);
    } catch {
      // Storage may be blocked; the tab then resets on reload.
    }
  }

  const models = useModels();
  const model = resolveModel(models.data?.items, modelId);
  const slow = useSlowModelConfirm(model);

  function submit(e: React.FormEvent) {
    e.preventDefault();
    const check = checkSequence(seq);
    if (check.issue) {
      setBlocked(true);
      inputRef.current?.focus();
      return;
    }
    slow.run(1, () => {
      requestStore.set(modelId ? { sequence: check.value, model_id: modelId } : { sequence: check.value });
      navigate('/result');
    });
  }

  return (
    <>
      <h2>{t('Predict the effect of every substitution in a 28-residue degron tile')}</h2>
      <p className="muted">
        {t('Assay: GPS (Zhang et al. 2023).')}{' '}
        {model ? <>{t('Model')} <code>{model.model_id}</code>. </> : null}
        {t('Development benchmark, not an external validation.')}
      </p>

      <div className="card input-card">
        <div className="tabs tabs--segmented" role="tablist" aria-label={t('How to choose a tile')}>
          <button type="button" role="tab" id="tab-paste" aria-selected={tab === 'paste'} aria-controls="panel-paste" onClick={() => setTab('paste')}>
            {t('Paste a sequence')}
          </button>
          <button type="button" role="tab" id="tab-protein" aria-selected={tab === 'protein'} aria-controls="panel-protein" onClick={() => setTab('protein')}>
            {t('Choose a protein')}
          </button>
        </div>

        {tab === 'paste' ? (
          <section role="tabpanel" id="panel-paste" aria-labelledby="tab-paste">
            <form onSubmit={submit} noValidate>
              <SequenceInput value={seq} onChange={(v) => { setSeq(v); setBlocked(false); }} forceShow={blocked} inputRef={inputRef} />
              <p className="input-card__note" role="note">
                <span className="label">{t('Warning')}</span>{' '}
                {t('The domain of a typed sequence is predicted from its sequence by the')} <Term id="domain">{t('domain gate')}</Term>{t(', not measured.')}{' '}
                {t('The model was trained only on tiles that behave as degrons (intrinsic wild-type PSI ≤ 4.0).')}
              </p>
              <div className="row">
                <button type="submit" className="primary" disabled={seq.trim().length === 0}>
                  {t('Predict')}
                </button>
                {seq.trim().length === 0 && <span className="muted">{t('Enter a sequence of exactly 28 amino acids.')}</span>}
              </div>
              <p className="muted input-card__privacy">
                {t("Your sequence is sent only to get the prediction and is kept in this page's memory. It is not stored in the address, in the browser storage or on the server, unless you save it to a project.")}
              </p>
            </form>
          </section>
        ) : (
          <section role="tabpanel" id="panel-protein" aria-labelledby="tab-protein">
            <ProteinSearch onSelect={(p) => navigate(`/protein/${p.uniprot_id}${modelQuery(modelId)}`)} />
            <p className="muted">{t('Reviewed human proteins. You then choose one of the 28-residue tiles of the protein.')}</p>
          </section>
        )}
      </div>
      {slow.dialog}
    </>
  );
}
