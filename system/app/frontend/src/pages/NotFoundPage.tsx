import { Link } from 'react-router-dom';
import { useDocumentTitle } from '../lib/hooks';
import { msg, tx } from '../i18n';

export function NotFoundPage() {
  useDocumentTitle(msg('Page not found'));
  return (
    <>
      <h1>{tx('Page not found')}</h1>
      <p><Link to="/">{tx('Go to the input page')}</Link></p>
    </>
  );
}
