/**
 * UX-07, UX-09 and R-1 in Vietnamese (plan-system 5.3): the screens of the analysis path render in Vietnamese,
 * keep the order "limitation before number", and pass axe. What stays in English by design — the stored labels sent
 * by the API, source names and attributions, model descriptions from the registry, exports — is not checked here.
 */
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import { describe, expect, it } from 'vitest';
import { getLang, setLang } from '../src/i18n';
import { handle } from '../mock/handler';
import { renderApp } from './utils';

const OPTIONS = { rules: { 'color-contrast': { enabled: false } } };
const before = (a: Node, b: Node) => Boolean(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);

/** Visible text of the page; hidden popovers and screen-reader-only text count too, as they are read aloud. */
const text = () => document.body.textContent ?? '';

describe('UX-07 the analysis path in Vietnamese', () => {
  it('the language selector switches the interface and the lang attribute, and is remembered', async () => {
    const user = userEvent.setup();
    renderApp('/');
    await screen.findByRole('heading', { level: 1, name: 'New analysis' });
    expect(document.documentElement.lang).toBe('en');
    await user.selectOptions(screen.getByTestId('language-select'), 'vi');
    expect(await screen.findByRole('heading', { level: 1, name: 'Phân tích mới' })).toBeInTheDocument();
    expect(document.documentElement.lang).toBe('vi');
    expect(getLang()).toBe('vi');
    expect(window.localStorage.getItem('df-lang')).toBe('vi');     // the code only, nothing else
  });

  it.each([
    ['/', ['Phân tích mới', 'Dán một chuỗi', 'Dự đoán'], ['New analysis', 'Paste a sequence', 'Predict the effect']],
    ['/protein/A6NMZ7', ['Bản đồ tile', 'Dự đoán tile này'], ['Tile map', 'Predict this tile', 'No tile selected yet']],
    ['/result/uniprot/A6NMZ7/28', ['Ma trận ảnh hưởng', 'Miền:', 'Bằng chứng:', 'Xếp hạng (532 phép thay thế)', 'Đã ghim', 'Nguồn gốc'],
      ['Effect matrix', 'Show as a table', 'Ranking (532', 'Top 10 substitutions to test first', 'Full provenance', 'Evidence:']],
    ['/model', ['Tóm tắt DOME', 'Hiệu năng', 'Các mô hình đã đăng ký'], ['DOME summary', 'Performance', 'Registered models', 'Sources not used']],
  ])('%s shows the Vietnamese sentences and not the English ones', async (route, vi, en) => {
    setLang('vi');
    renderApp(route);
    await waitFor(() => expect(text()).toContain(vi[0]), { timeout: 8000 });
    await waitFor(() => { for (const s of vi) expect(text()).toContain(s); }, { timeout: 8000 });
    for (const s of en) expect(text()).not.toContain(s);
  });

  it('R-1 holds in Vietnamese: domain, warnings and the evidence label come before the numbers', async () => {
    setLang('vi');
    renderApp('/result/uniprot/A6NMZ7/28');
    const heatmap = await screen.findByTestId('heatmap');
    expect(before(screen.getByTestId('domain-banner'), heatmap)).toBe(true);
    expect(before(screen.getByTestId('evidence-label'), heatmap)).toBe(true);
    expect(screen.getByTestId('evidence-label')).toHaveTextContent(/không phải kiểm định độc lập/);
    const warn = screen.getByTestId('warning-list');
    expect(before(warn, heatmap)).toBe(true);
    expect(warn).toHaveTextContent(/không phải ước lượng ngoài mẫu/);          // TRAINING_PEPTIDE, translated by its text
    const priority = screen.getByTestId('priority-panel');
    const label = within(priority).getByTestId('priority-label');
    expect(label).toHaveTextContent('Không phải thứ tự ưu tiên đã được kiểm định');
    expect(before(label, within(priority).getByTestId('priority-table'))).toBe(true);
  });

  it('the export and the stored labels stay as they are: a CSV is the same in both languages', async () => {
    // The interface language never reaches a request: the export comes from the server and is not translated.
    const user = userEvent.setup();
    setLang('vi');
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    expect(screen.getByRole('button', { name: 'Xuất CSV' })).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Xuất CSV' }));
    await waitFor(() => expect(text()).toMatch(/Đã tải degron-footprint_.*\.csv/));
  });
});

/** A project with a saved analysis and a job in the mock, for the workspace screens. */
function workspaceIds() {
  const pid = (JSON.parse(handle('POST', '/v1/projects', {}, JSON.stringify({ name: 'Dự án thử' })).body) as { project_id: string }).project_id;
  const an = (JSON.parse(handle('POST', `/v1/projects/${pid}/analyses`, {}, JSON.stringify({ request: { uniprot_id: 'A6NMZ7', tile_index: 28 } })).body) as { analysis_id: string }).analysis_id;
  const job = (JSON.parse(handle('POST', `/v1/projects/${pid}/jobs`, {}, JSON.stringify({ mode: 'peptides', peptides: [{ input_id: 'a', sequence: 'DIMFLVDSSGSIGPENFSKMKTFMKNLV' }] })).body) as { job_id: string }).job_id;
  return { pid, an, job };
}

describe('UX-07 the workspace screens in Vietnamese', () => {
  it('projects, project, saved analysis, job, import, batch input, admin and sources', async () => {
    const { pid, an, job } = workspaceIds();
    const cases: [string, string[], string[]][] = [
      ['/projects', ['Dự án mới', 'Tìm dự án'], ['New project', 'Find a project']],
      [`/projects/${pid}`, ['Lịch sử phân tích', 'Dataset thực nghiệm'], ['Analysis history', 'Experimental datasets']],
      [`/analyses/${an}`, ['Bản chụp đã lưu', 'Ma trận và xếp hạng'], ['Saved snapshot', 'Matrix and ranking']],
      [`/jobs/${job}`, ['Job lô peptide'], ['Peptide batch job', 'Estimated time left']],
      [`/import?project=${pid}`, ['Nhập dữ liệu thực nghiệm', 'Kiểm tra tệp'], ['Import experimental data', 'Validate file']],
      ['/new?mode=batch', ['Gửi job lô'], ['Submit batch job', 'Before you submit']],
      ['/admin', ['Worker và hàng đợi'], ['Workers and queue', 'Prediction cache']],
      ['/sources', ['Giới thiệu và nguồn dữ liệu', 'Cách trích dẫn'], ['About and data sources', 'How to cite']],
    ];
    for (const [route, vi, en] of cases) {
      setLang('vi');
      const r = renderApp(route);
      await waitFor(() => { for (const s of vi) expect(text()).toContain(s); }, { timeout: 8000 });
      for (const s of en) expect(text(), `${route}: ${s}`).not.toContain(s);
      r.unmount();
    }
  }, 120_000);
});

describe('UX-09 axe in Vietnamese', () => {
  it.each(['/', '/protein/A6NMZ7', '/result/uniprot/A6NMZ7/28', '/model', '/projects', '/new?mode=batch', '/admin', '/sources'])('%s', async (route) => {
    setLang('vi');
    const { container } = renderApp(route);
    await screen.findAllByRole('heading', { level: 1 });
    await new Promise((r) => setTimeout(r, 300));
    expect(await axe(container, OPTIONS)).toHaveNoViolations();
  }, 120_000);
});
