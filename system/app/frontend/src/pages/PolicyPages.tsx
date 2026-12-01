import { Link } from 'react-router-dom';
import { Banner, Skeleton } from '../components/ui';
import { useMe } from '../lib/auth';
import { useDocumentTitle } from '../lib/hooks';
import { msg, useT } from '../i18n';

/**
 * Block D, plan-system 8.4 / D9: the privacy notice and the terms of the public demo. Shown before the registration
 * form (RegisterPage) and from the sidebar. The statements follow the D-S1 decisions (system/scope-change-2026-11-29.md):
 * Q6 retention 30 days with a notice 5 days before, Q8 an e-mail service, R-7 no training on user data, and the
 * administrator's counts-only view. In the local mode the page says what is true there instead.
 */
export function PrivacyPage() {
  useDocumentTitle(msg('Privacy notice'));
  const t = useT();
  const me = useMe();
  if (me.isPending) return <Skeleton lines={4} />;
  if (me.data?.kind === 'local') {
    return (
      <div className="stack prose" data-testid="privacy-page">
        <h1>{t('Privacy notice')}</h1>
        <p>{t('This installation runs on your computer. What you save stays in its database and project folder until you delete it; nothing is sent elsewhere unless you switch on a lookup of a public database, which sends an identifier only.')}</p>
      </div>
    );
  }
  return (
    <div className="stack prose" data-testid="privacy-page">
      <h1>{t('Privacy notice')}</h1>
      <Banner tone="info" title={t('In short')}>
        {t('Your projects are yours: only you and the people you share a project with can open it. The administrator sees counts, never your sequences, data or results. Nothing is used to train a model.')}
      </Banner>
      <h2>{t('What is stored')}</h2>
      <ul>
        <li>{t('Your account: e-mail address, display name and a one-way hash of your password.')}</li>
        <li>{t('What you choose to save: projects, analyses with the sequences scored, jobs, imported measurements and comparisons. A score you only preview is not stored.')}</li>
        <li>{t('Sign-in sessions and e-mail links, as one-way hashes only.')}</li>
        <li>{t('An audit log of account events (sign-in, changes of role or limits, deletions) holding ids and times, never content, a password or an address.')}</li>
      </ul>
      <h2>{t('Where and for how long')}</h2>
      <ul>
        <li>{t('In the database and the file store of this demo server.')}</li>
        <li>{t('Until you delete it. An account not signed in for 30 days is deleted with what it owns; a notice goes to its address 5 days before.')}</li>
        <li>{t('When the demo is taken down, every account and project is deleted.')}</li>
        <li>{t('Backups of the server follow the same rules and are deleted with it.')}</li>
      </ul>
      <h2>{t('Who sees it')}</h2>
      <ul>
        <li>{t('You, and the members of a project you share, by the role you give them (editor or viewer).')}</li>
        <li>{t('The administrator sees accounts with counts and states, never the contents of a project.')}</li>
      </ul>
      <h2>{t('What leaves the server')}</h2>
      <p>{t('Only e-mail: the e-mail service receives your address and a message with a link or a notice. No sequence, measurement or result is ever sent, and there is no tracking or analytics.')}</p>
      <h2>{t('How to delete')}</h2>
      <p>{t('Delete a project from its page, or your whole account from')}{' '}<Link to="/account">{t('Your account')}</Link>{t('. Deletion removes the files as well.')}</p>
      <p className="muted">{t('Research prototype, not a diagnostic tool. Questions: contact the administrator of this instance.')}</p>
    </div>
  );
}

export function TermsPage() {
  useDocumentTitle(msg('Terms of use'));
  const t = useT();
  return (
    <div className="stack prose" data-testid="terms-page">
      <h1>{t('Terms of use')}</h1>
      <ul>
        <li>{t('Degron Footprint is a research prototype made for a thesis. Scores describe one assay (GPS, Zhang et al. 2023), come from a development-stage model and are not a probability of disease or a diagnosis.')}</li>
        <li>{t('This demo runs for a limited time with no guarantee of availability; it may be taken down, with its data, when its free hosting ends.')}</li>
        <li>{t('Do not upload data that identifies a person (for example patient data).')}</li>
        <li>{t('Limits apply to projects, jobs and storage; automated or abusive use may lead to the account being locked.')}</li>
        <li>{t('Reference data keep their own licences and attributions (ClinVar, UniProt, AlphaFold DB and the GPS screen), shown where they are used and on the data sources page.')}</li>
      </ul>
      <p><Link to="/privacy">{t('Privacy notice')}</Link>{' · '}<Link to="/sources">{t('Data & sources')}</Link></p>
    </div>
  );
}
