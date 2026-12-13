// Scenes of the demo video. Usage: DEMO_ENV_FILE=… node record.mjs [scene …]   (no name: all, in order)
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { BASE, WORK, Scene, request } from './lib.mjs';
import { creds, mailToken } from './setup.mjs';

const c = creds();
const meta = () => (existsSync(join(WORK, 'meta.json')) ? JSON.parse(readFileSync(join(WORK, 'meta.json'), 'utf8')) : {});
const remember = (o) => writeFileSync(join(WORK, 'meta.json'), JSON.stringify({ ...meta(), ...o }));
const PROJECT = 'Khảo sát ELANE';
const [ACC, TILE] = ['P08246', 5];   // ELANE: measured, in domain, many ClinVar variants, structure prepared
const SEQ = 'DIMFLVDSSGSIGPENFSKMKTFMKNLV';

async function signedIn(who) {
  const api = await request.newContext({ baseURL: BASE, extraHTTPHeaders: { Origin: BASE } });
  const r = await api.post('/v1/auth/login', { data: { email: c[who].email, password: c[who].password } });
  if (r.status() !== 200) throw new Error(`sign-in of ${who}: HTTP ${r.status()}`);
  const state = await api.storageState();
  await api.dispose();
  return state;
}

/** Wait for a scored matrix, confirming the slow-model dialog when it appears; the wait is shortened in the video. */
async function scored(s) {
  await s.wait(async () => {
    const start = s.page.getByRole('button', { name: 'Vẫn chạy' });
    try { await start.waitFor({ state: 'visible', timeout: 1500 }); await s.click(start, 0.3); } catch { /* not asked */ }
    await s.page.getByTestId('heatmap').waitFor({ timeout: 400_000 });
  }, 2.5);
  await s.pause(1);
}

async function card(name, html, seconds) {
  const s = await Scene.open(name);
  await s.page.setContent(`<!doctype html><meta charset="utf-8"><body style="margin:0;height:100vh;display:flex;flex-direction:column;
    align-items:center;justify-content:center;text-align:center;gap:22px;background:#111827;color:#f9fafb;
    font-family:'DejaVu Sans',sans-serif;padding:0 90px">${html}</body>`);
  await s.start();
  await s.pause(seconds);
  await s.end();
}
const h1 = (t) => `<div style="font-size:52px;font-weight:700">${t}</div>`;
const p = (t, size = 26, colour = '#d1d5db') => `<div style="font-size:${size}px;color:${colour};line-height:1.55">${t}</div>`;

async function run(name, state, body) {
  const s = await Scene.open(name, { storageState: state });
  try {
    await body(s);
  } catch (e) {
    await s.fail(e);
  }
  await s.end();
}

const scenes = {
  '00-intro': () => card('00-intro',
    h1('Degron Footprint') +
    p('Dự đoán ảnh hưởng của đột biến lên degron ở mức residue', 32, '#f9fafb') +
    p('Video demo ứng dụng · Phần 1: người dùng · Phần 2: quản trị viên') +
    p('Luận văn CT553H · Đại học Cần Thơ', 22) +
    p('Nguyên mẫu nghiên cứu — không phải công cụ chẩn đoán, chưa phải kiểm chứng sinh học.<br>Tài khoản trong video là giả lập, chạy trên một bản cài riêng.', 21, '#fbbf24'), 7),

  '10-guest': () => run('10-guest', undefined, async (s) => {
    const pg = s.page;
    await s.go('/');
    await s.start();
    await s.cap('Khách chưa đăng nhập: xem tile mẫu, thẻ mô hình và nguồn dữ liệu');
    await s.settle();
    await s.click(pg.getByRole('link', { name: /A6NMZ7, tile 28/ }));
    await scored(s);
    await s.cap('Kết quả mẫu (chỉ đọc): trạng thái miền và cảnh báo đứng trước điểm số');
    await s.pause(2);
    await s.scrollTo(pg.getByTestId('heatmap'), 110);
    await s.cap('Mỗi ô là một phép thay thế amino acid; màu là xác suất P(ΔPSI ≥ 1)');
    await s.pause(2);
  }),

  '11-register': () => run('11-register', undefined, async (s) => {
    const pg = s.page;
    await s.go('/');
    await s.start();
    await s.cap('Đăng ký: email, tên hiển thị, mật khẩu từ 12 ký tự và đồng ý điều khoản');
    await s.click(pg.getByRole('link', { name: 'Đăng ký' }).first());
    await s.type(pg.locator('input[name=email]'), c.user.email);
    await s.type(pg.locator('input[name=display_name]'), c.user.name);
    await s.type(pg.locator('input[name=password]'), c.user.password, 15);
    await s.type(pg.locator('input[name=repeat]'), c.user.password, 15);
    await s.click(pg.locator('input[name=agree]'));
    await s.click(pg.getByTestId('register-form').locator('button[type=submit]'), 1.5);
    await s.cap('Bản demo không gửi thư ra ngoài: liên kết xác nhận lấy từ hộp thư đi trong CSDL');
    await s.pause(1.5);
    await s.go(`/verify#token=${mailToken(c.user.email)}`);
    await s.pause(1.5);
    await s.cap('Địa chỉ đã xác nhận — giờ đăng nhập');
    await s.click(pg.locator('#main').getByRole('link', { name: 'Đăng nhập' }));
    await s.type(pg.locator('input[name=email]'), c.user.email, 25);
    await s.type(pg.locator('input[name=password]'), c.user.password, 15);
    await s.click(pg.getByTestId('sign-in-form').locator('button[type=submit]'), 2);
  }),

  '12-sequence': async () => run('12-sequence', await signedIn('user'), async (s) => {
    const pg = s.page;
    await s.go('/');
    await s.start();
    await s.cap('Phân tích một peptide: dán chuỗi tile đúng 28 amino acid');
    await s.type(pg.locator('#panel-sequence input, #panel-sequence textarea, input[placeholder*="DIMFL"]').first(), SEQ, 60);
    await s.click(pg.getByRole('button', { name: 'Dự đoán', exact: true }), 0.6);
    await s.cap('ESM-2 35M + LoRA chấm 532 phép thay thế trên CPU; đoạn chờ được tua nhanh', 3);
    await scored(s);
    await s.cap('Chuỗi gõ tay: miền do cổng miền dự đoán, không phải đo được');
    await s.scrollTo(pg.getByTestId('domain-banner'), 90);
    await s.pause(2);
    await s.scrollTo(pg.getByTestId('heatmap'), 110);
    await s.cap('Rê chuột lên một ô để xem giá trị, nhấp để chọn');
    const cells = pg.locator('[data-testid="heatmap"] [role="gridcell"]');
    for (const i of [22, 82, 85]) { await s.hover(cells.nth(i), { scroll: false }); await s.pause(0.9); }
    await s.click(cells.nth(82), 2);
    await s.cap('Cột Footprint: trung bình 19 phép thay thế ở mỗi vị trí');
    await s.hover(pg.getByTestId('footprint-track'), { scroll: false });
    await s.pause(2);
    await s.scrollTo(pg.getByTestId('priority-table'), 160);
    await s.cap('10 phép thay thế nên thử trước — chưa phải thứ tự ưu tiên đã được kiểm định');
    await s.pause(2.5);
    await s.cap('Bảng xếp hạng đủ 532 phép, lọc theo vị trí và amino acid');
    await s.pause(2);
    const csv = pg.getByRole('button', { name: 'Xuất CSV' });
    await s.scrollTo(csv, 420);
    await s.cap('Xuất CSV / JSON kèm mô hình, nguồn gốc và nhãn bằng chứng');
    await s.click(csv, 2);
  }),

  '13-protein': async () => run('13-protein', await signedIn('user'), async (s) => {
    const pg = s.page;
    await s.go('/');
    await s.start();
    await s.cap('Hoặc chọn protein người theo ký hiệu gen / mã UniProt, ví dụ ELANE');
    await s.click(pg.locator('#tab-protein'));
    await s.type(pg.getByRole('combobox', { name: 'Ký hiệu gen hoặc mã UniProt' }), 'ELANE', 120);
    await s.click(pg.getByRole('option', { name: /P08246/ }), 1.5);
    await s.cap('Bản đồ tile phân biệt: trong miền, ngoài miền, đo không tin cậy, chưa biết');
    await s.scrollTo(pg.getByRole('radio').first(), 260);
    await s.cap('Chọn tile 5 rồi dự đoán; đoạn chờ được tua nhanh');
    await s.click(pg.getByRole('radio', { name: /^tile 5,/ }), 1);
    await s.click(pg.getByRole('button', { name: 'Dự đoán tile này' }), 0.6);
    await scored(s);
    await s.cap('Lớp phủ ΔPSI đo được: dữ liệu huấn luyện, không phải kiểm chứng');
    await s.scrollTo(pg.getByRole('checkbox', { name: 'ΔPSI đo được' }), 170);
    await s.click(pg.getByRole('checkbox', { name: 'ΔPSI đo được' }), 2);
    await s.cap('Biến thể ClinVar và đặc điểm UniProt, kèm ghi công nguồn');
    await s.click(pg.getByRole('checkbox', { name: 'Biến thể ClinVar' }), 1.5);
    await s.click(pg.getByRole('checkbox', { name: 'Đặc điểm UniProt' }), 1.5);
    await s.scrollTo(pg.getByTestId('heatmap'), 150, 1400);
    await s.pause(2.5);
    await s.cap('Đổi cách nhìn: điểm thô, độ phân tán giữa các seed, hoặc dạng bảng');
    await s.click(pg.getByRole('radio', { name: 'Điểm thô' }), 1.8);
    await s.click(pg.getByRole('radio', { name: 'Độ phân tán giữa các seed' }), 1.8);
    await s.click(pg.getByRole('button', { name: 'Hiện dạng bảng' }), 2);
    await s.click(pg.getByRole('button', { name: 'Hiện heatmap' }), 0.8);
    await s.click(pg.getByRole('radio', { name: /Xác suất/ }), 0.6);
    await s.scrollTo(pg.getByTestId('structure-section'), 100);
    await s.cap('Cấu trúc dự đoán của AlphaFold, tô theo footprint; kéo để xoay');
    await s.click(pg.getByTestId('structure-toggle'), 0.5);
    await s.wait(() => pg.locator('[data-testid="structure-canvas"] canvas').waitFor({ timeout: 90_000 }), 1.5);
    await s.pause(2.5);
    await s.scrollTo(pg.getByTestId('structure-canvas'), 160);
    await s.hover(pg.getByTestId('structure-canvas'), { scroll: false });
    const box = await pg.getByTestId('structure-canvas').boundingBox();
    const [x, y] = [box.x + box.width / 2, box.y + box.height / 2];
    await pg.mouse.move(x - 120, y);
    await pg.mouse.down();
    for (let i = 0; i <= 45; i++) { await pg.mouse.move(x - 120 + i * 6, y + Math.sin(i / 9) * 30); await s.pause(0.04); }
    await pg.mouse.up();
    s.xy = [x + 150, y];
    await s.cap('Hoặc tô theo độ tin cậy pLDDT — dưới 70 là không đáng tin');
    await s.click(pg.getByRole('radio', { name: 'Tô theo pLDDT' }), 2.5);
  }),

  '14-project': async () => run('14-project', await signedIn('user'), async (s) => {
    const pg = s.page;
    await s.go(`/result/uniprot/${ACC}/${TILE}`, 0.5);
    await pg.getByTestId('heatmap').waitFor({ timeout: 400_000 });
    await s.start();
    await s.cap('Lưu phân tích vào dự án: giữ nguyên kết quả, mô hình và chú giải của ngày lưu');
    await s.click(pg.getByRole('button', { name: 'Lưu vào dự án' }));
    await s.type(pg.getByRole('dialog').getByRole('textbox'), PROJECT);
    await s.click(pg.getByRole('button', { name: 'Tạo và dùng' }), 1.2);
    await s.click(pg.getByRole('dialog').getByRole('button', { name: 'Lưu', exact: true }), 2.5);
    await pg.waitForURL(/\/analyses\//);
    remember({ analysis: new URL(pg.url()).pathname });
    await s.pause(1.5);
    await s.cap('So sánh với mô hình khác: chỉ mô tả chỗ giống và khác, không nói mô hình nào đúng');
    await s.click(pg.getByRole('tab', { name: 'Mô hình khác' }));
    await s.click(pg.getByRole('button', { name: 'So sánh với mô hình khác' }), 1);
    await s.wait(async () => {
      const link = pg.getByTestId('model-comparison-list').getByRole('link').first();
      await link.or(pg.getByTestId('model-comparison')).first().waitFor({ timeout: 200_000 });
      if (!/model-comparisons/.test(pg.url())) await s.click(link, 1);
      await pg.getByTestId('model-comparison').waitFor({ timeout: 200_000 });
    });
    await s.pause(2);
    await s.scrollTo(pg.getByTestId('model-scatter').or(pg.getByTestId('model-diff-heatmap')).first(), 120, 1200);
    await s.pause(3);
    await s.go('/projects', 0.8);
    await s.cap('Trang dự án: lịch sử phân tích, job, dữ liệu thực nghiệm và thành viên');
    await s.click(pg.getByRole('link', { name: PROJECT }).first(), 2);
    remember({ project: new URL(pg.url()).pathname.split('/').pop() });
    await s.cap('Chủ dự án mời người khác với vai trò Xem hoặc Biên tập');
    await s.type(pg.getByTestId('invite-form').getByRole('textbox'), c.colleague.email, 30);
    await s.click(pg.getByTestId('invite-form').getByRole('button', { name: 'Mời' }), 2.5);
  }),

  '15-scan': async () => run('15-scan', await signedIn('user'), async (s) => {
    const pg = s.page;
    await s.go(`/new?project=${meta().project}`);
    await s.start();
    await s.cap('Quét cả protein: mọi cửa sổ 28 residue chạy thành job nền, ví dụ PTEN');
    await s.click(pg.getByRole('radio', { name: /Cả protein/ }), 1);
    const model = pg.getByRole('combobox', { name: 'Mô hình' }).or(pg.locator('select').first()).first();
    await s.hover(model);
    await model.selectOption('m3-ext4.0-platt-v1');
    await s.cap('Chọn mô hình: ở đây dùng mô hình nhanh m3 cho lượt quét');
    await s.settle();
    await s.type(pg.getByRole('combobox', { name: 'Ký hiệu gen hoặc mã UniProt' }), 'PTEN', 120);
    await s.click(pg.getByRole('option', { name: /P60484/ }), 1.5);
    await s.cap('Xem trước: số cửa sổ và đoạn không được phủ, rồi mới gửi');
    await s.scrollTo(pg.getByTestId('protein-preview'), 110);
    await s.pause(2.5);
    await s.settle();
    await s.click(pg.getByRole('button', { name: 'Gửi job protein' }), 1);
    await pg.waitForURL(/\/jobs\//);
    remember({ job: new URL(pg.url()).pathname });
    await s.cap('Một worker riêng xử lý job; đóng trình duyệt thì job vẫn chạy', 3);
    await s.wait(() => pg.getByTestId('protein-coverage').or(pg.getByTestId('protein-footprint')).first().waitFor({ timeout: 900_000 }), 2.5);
    await s.pause(2);
    const chart = pg.getByTestId('protein-footprint-chart').or(pg.getByTestId('protein-footprint')).first();
    await s.scrollTo(chart, 130, 1200);
    await s.cap('Footprint dọc theo protein; tile ngoài miền của mô hình bị từ chối chấm');
    await s.pause(3.5);
    await s.scrollTo(pg.getByTestId('job-item-table'), 130, 1200);
    await s.cap('Trạng thái từng cửa sổ, mở được từng kết quả');
    await s.pause(3);
  }),

  '16-import': async () => run('16-import', await signedIn('user'), async (s) => {
    const pg = s.page;
    // Synthetic numbers from a fixed seed: they demonstrate the workflow and are not measurements.
    const wt = 'EPTRQVFAVQRIFENGYDPVNLLNDIVI';   // ELANE tile 5, residues 93-120
    let x = 17;
    const rnd = () => (x = (x * 48271) % 2147483647) / 2147483647;
    const rows = ['peptide_id,wt_sequence,position,wt_aa,mut_aa,observed_value,replicate_id,uniprot_id,reference_release,start_pos'];
    for (let pos = 1; pos <= 28; pos++) {
      for (const aa of ['A', 'D', 'P']) {
        if (aa === wt[pos - 1]) continue;
        rows.push(`demo_elane_t5,${wt},${pos},${wt[pos - 1]},${aa},${(rnd() * 1.6 - 0.3).toFixed(3)},r1,P08246,2026_03,93`);
      }
    }
    const csv = join(WORK, 'du-lieu-minh-hoa-elane.csv');
    writeFileSync(csv, rows.join('\n') + '\n');
    await s.go(`/import?project=${meta().project}`);
    await s.start();
    await s.cap('Nhập dữ liệu đo (CSV/TSV). Số trong tệp này là giả lập, chỉ để minh hoạ luồng nhập');
    const file = pg.locator('input[type=file]');
    await s.hover(file);
    await file.setInputFiles(csv);
    await s.pause(1);
    await s.type(pg.getByRole('textbox', { name: /^Tên dataset/ }), 'Dữ liệu minh hoạ (giả lập)', 30);
    await s.type(pg.getByRole('textbox', { name: /^Nguồn hoặc trích dẫn/ }), 'Số giả lập cho video demo, không phải phép đo', 15);
    await s.type(pg.getByRole('textbox', { name: /^Mô tả tham chiếu/ }), 'ELANE, tile 5 (residue 93-120)', 15);
    await s.cap('Tệp được kiểm tra trước khi ghi: lỗi sẽ chặn, cảnh báo phải xác nhận');
    await s.click(pg.locator('form button[type=submit]').first(), 1.5);
    const report = pg.getByTestId('validation-report');
    await report.waitFor();
    await s.scrollTo(report, 90, 1200);
    await s.pause(3);
    await s.click(pg.getByRole('button', { name: 'Lưu dataset (commit)' }), 2);
    await pg.waitForURL(/\/datasets\//, { timeout: 60_000 });
    await s.cap('Mỗi tệp thành một phiên bản bất biến; chỉ để so sánh, không huấn luyện lại mô hình');
    await s.pause(2);
    await s.go(meta().analysis, 1);
    await s.click(pg.getByRole('tab', { name: 'So sánh', exact: true }), 1);
    await s.cap('Trên phân tích đã lưu: so dự đoán với dữ liệu đã nhập (ở đây là số giả lập)');
    const panel = pg.getByRole('tabpanel');
    const select = panel.locator('select').first();
    await s.hover(select);
    await select.selectOption({ index: 1 });
    await s.pause(0.8);
    await s.click(panel.getByRole('button', { name: 'So sánh', exact: true }), 1);
    const result = pg.getByTestId('comparison-result');
    await result.waitFor();
    await s.scrollTo(result, 100, 1200);
    await s.pause(2.5);
    await s.scrollTo(pg.getByTestId('comparison-charts').or(result).first(), 100, 1400);
    await s.pause(3);
  }),

  '16b-member': async () => run('16b-member', await signedIn('colleague'), async (s) => {
    const pg = s.page;
    await s.go('/account');
    await s.start();
    await s.cap('Phía người được mời (Trần Bình): chấp nhận lời mời trong trang tài khoản');
    await s.settle();
    await s.click(pg.getByTestId('invitations').getByRole('button', { name: 'Chấp nhận' }), 1.5);
    await s.go('/projects', 0.8);
    await s.cap('Vai trò Xem: đọc và xuất tệp được, không thấy nút sửa, mời hay xoá');
    await s.click(pg.getByRole('link', { name: PROJECT }).first(), 3);
  }),

  '17-reference': async () => run('17-reference', await signedIn('user'), async (s) => {
    const pg = s.page;
    await s.go('/model');
    await s.start();
    await s.cap('Thẻ mô hình: dữ liệu, hiệu chuẩn, số liệu đánh giá và giới hạn đã biết');
    await s.pause(2);
    await s.scrollTo(pg.getByTestId('metrics-table'), 110, 1800);
    await s.pause(3);
    await s.scrollTo(pg.locator('h1'), 120, 700);
    await s.hide();
    await s.click(pg.getByRole('link', { name: 'Dữ liệu & nguồn' }).first(), 1);
    await s.cap('Nguồn dữ liệu, phiên bản và giấy phép');
    await s.scrollTo(pg.getByTestId('sources-table'), 110, 1500);
    await s.pause(3);
    await s.scrollTo(pg.locator('h1'), 120, 700);
    await s.cap('Giao diện song ngữ Việt – Anh và chế độ sáng / tối');
    await s.click(pg.getByTestId('language-toggle').first(), 2);
    await s.click(pg.getByTestId('theme-toggle').first(), 2);
    await s.click(pg.getByTestId('language-toggle').first(), 1.2);
    await s.click(pg.getByTestId('theme-toggle').first(), 1.2);
  }),

  '20-admin-card': () => card('20-admin-card', h1('Phần 2 — Quản trị viên') +
    p('Tài khoản, phiên đăng nhập, hạn mức, mô hình, job và nhật ký kiểm toán') +
    p('Quản trị viên chỉ thấy số đếm và trạng thái, không thấy chuỗi hay kết quả của người dùng.', 22, '#fbbf24'), 5),

  '21-admin': () => run('21-admin', undefined, async (s) => {
    const pg = s.page;
    const open = async (name, after) => {
      await s.hide();
      await s.click(pg.locator('#admin-rail').getByRole('link', { name, exact: true }), after);
    };
    await signedIn('colleague'); // a session for the "sign out everywhere" step
    await s.go('/sign-in');
    await s.start();
    await s.cap('Quản trị viên đăng nhập và vào thẳng bảng điều khiển riêng');
    await s.type(pg.locator('input[name=email]'), c.admin.email, 25);
    await s.type(pg.locator('input[name=password]'), c.admin.password, 15);
    await s.click(pg.getByTestId('sign-in-form').locator('button[type=submit]'), 2);
    await s.cap('Tổng quan: mô hình đang phục vụ, worker, hàng đợi, tài khoản, dung lượng');
    await s.pause(3.5);

    await open('Tài khoản', 1.5);
    await s.cap('Tài khoản: khoá và mở khoá, đổi vai trò, cấp mã đặt lại mật khẩu');
    await s.pause(1);
    const row = (email) => pg.getByRole('row').filter({ hasText: email });
    await s.click(row(c.third.email).getByRole('button', { name: /^Khoá/ }), 2);
    await s.click(row(c.third.email).getByRole('button', { name: /^Mở khoá/ }), 1.5);
    await s.cap('Đặt hạn mức riêng cho một tài khoản');
    await s.click(row(c.user.email).getByRole('button', { name: /^Hạn mức/ }), 1);
    const jobs = pg.getByRole('dialog').locator('input').nth(1);
    await s.click(jobs, 0.2);
    await jobs.fill('');
    await jobs.pressSequentially('40', { delay: 150 });
    await s.pause(1);
    await s.click(pg.getByRole('dialog').getByRole('button', { name: 'Lưu hạn mức' }), 1.5);

    await open('Phiên đăng nhập', 1.5);
    await s.cap('Phiên đăng nhập: buộc một tài khoản đăng xuất khỏi mọi thiết bị');
    await s.click(row(c.colleague.email).getByRole('button', { name: /^Đăng xuất mọi nơi/ }), 1.5);
    await s.click(pg.getByRole('dialog').getByRole('button', { name: 'Đăng xuất mọi nơi' }), 2);

    await open('Hạn mức', 1.2);
    await s.cap('Trần số tài khoản và hạn mức mặc định cho tài khoản mới');
    await s.pause(3);
    await open('Mức sử dụng', 1.2);
    await s.cap('Mức sử dụng theo ngày — chỉ là số đếm');
    await s.pause(3);
    await open('Mô hình', 1.2);
    await s.cap('Mô hình: nạp lại và kiểm mã hash của trọng số đang phục vụ');
    await s.click(pg.getByRole('button', { name: 'Nạp lại mô hình và kiểm hash' }), 3.5);
    await open('Job và worker', 1.2);
    await s.cap('Job và worker: theo dõi hàng đợi và tiến trình xử lý');
    await s.pause(3);
    await open('Nhật ký kiểm toán', 1.2);
    await s.cap('Nhật ký kiểm toán ghi việc gì, ai làm, lúc nào; xuất được CSV');
    await s.pause(2);
    await s.click(pg.getByRole('button', { name: 'Xuất trang này ra CSV' }), 2);
    await s.hide();
    await s.click(pg.getByTestId('admin-sign-out'), 1.5);
  }),

  '99-outro': () => card('99-outro', h1('Hết phần demo') +
    p('Điểm số mô tả một assay (GPS, Zhang et al. 2023) trên một benchmark phát triển;<br>không phải xác suất mắc bệnh và chưa được kiểm chứng sinh học.', 26, '#fbbf24') +
    p('Video quay trên bản cài cục bộ; ứng dụng chưa được triển khai công khai.', 24), 6),
};

const wanted = process.argv.slice(2);
for (const name of wanted.length ? wanted : Object.keys(scenes)) await scenes[name]();
