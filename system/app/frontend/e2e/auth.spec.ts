import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Page } from '@playwright/test';

/**
 * AUTH-15 / RBAC-13 in a real browser, on the mock API switched to the accounts mode (block D, phase D5): register →
 * confirm the address → sign in → create a project → sign out, the guest demo, axe in both themes, and the 360 px
 * layout. The mock keeps one "current" account in memory, so the spec resets it before each case. The local-mode
 * behaviour is what every other spec of this folder runs on.
 */
const PASSWORD = 'correct horse battery staple';
const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'];

async function accountsMode(page: Page) {
  const r = await page.request.post('/__mock/mode', { data: { mode: 'accounts' } });
  expect(r.ok()).toBeTruthy();
}

async function lastLink(page: Page): Promise<string> {
  const r = await page.request.get('/__mock/outbox');
  return ((await r.json()) as { link: string }).link;
}

async function axeClean(page: Page) {
  for (const theme of ['light', 'dark']) {
    await page.evaluate((t) => document.documentElement.setAttribute('data-theme', t), theme);
    const res = await new AxeBuilder({ page }).withTags(TAGS).analyze();
    expect(res.violations, `${theme}: ${res.violations.map((v) => v.id).join(', ')}`).toEqual([]);
  }
}

test.afterEach(async ({ page }) => {
  await page.request.post('/__mock/mode', { data: { mode: 'local' } });
});

test('AUTH-15 register, confirm, sign in, create a project, sign out', async ({ page }) => {
  await accountsMode(page);
  await page.goto('/register');
  await expect(page.getByText('Before you register')).toBeVisible();
  await axeClean(page);
  await page.getByLabel(/E-mail address/).fill('e2e@example.org');
  await page.getByLabel(/Display name/).fill('E2E Person');
  await page.getByLabel(/^Password/).fill(PASSWORD);
  await page.getByLabel(/Repeat the password/).fill(PASSWORD);
  await page.getByRole('checkbox').check();
  await page.getByRole('button', { name: 'Register' }).click();
  await expect(page.getByRole('heading', { name: 'Check your inbox' })).toBeVisible();

  const link = await lastLink(page);
  expect(link).toMatch(/^\/verify#token=/);
  await page.goto(link);
  await expect(page.getByText('Address confirmed')).toBeVisible();
  expect(page.url()).not.toContain('token=');                                // the token leaves the address bar

  await page.goto('/projects');                                               // a guest is sent to sign in, with the way back
  await expect(page).toHaveURL(/\/sign-in\?next=%2Fprojects$/);
  await axeClean(page);
  await page.getByLabel(/E-mail address/).fill('e2e@example.org');
  await page.getByLabel(/^Password/).fill(PASSWORD);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page).toHaveURL(/\/projects$/);
  await expect(page.getByTestId('user-block').getByText('E2E Person')).toBeVisible();

  await page.getByRole('button', { name: 'New project' }).click();
  await page.getByRole('dialog').getByLabel(/Name/).fill('E2E account project');
  await page.getByRole('dialog').getByRole('button', { name: 'Create project' }).click();
  await expect(page.getByRole('heading', { name: 'E2E account project' })).toBeVisible();
  await expect(page.getByTestId('members-panel')).toBeVisible();
  await axeClean(page);

  await page.getByTestId('user-menu-button').click();
  await page.getByTestId('sign-out').click();
  await expect(page.getByTestId('guest-home')).toBeVisible();
  await page.goto('/projects');
  await expect(page).toHaveURL(/\/sign-in/);
});

test('UC-19 the guest demo scores the sample tile and offers no save', async ({ page }) => {
  await accountsMode(page);
  await page.goto('/');
  await expect(page.getByTestId('guest-home')).toBeVisible();
  await axeClean(page);
  await page.getByRole('link', { name: 'A6NMZ7, tile 28' }).click();
  await expect(page.getByTestId('heatmap')).toBeVisible();
  await expect(page.getByTestId('guest-note')).toBeVisible();
  await expect(page.getByRole('button', { name: /Save to project/ })).toHaveCount(0);
});

test('AUTH-15 an open redirect in ?next is dropped', async ({ page }) => {
  await accountsMode(page);
  await page.request.post('/v1/auth/register', { data: { email: 'r@example.org', display_name: 'R', password: PASSWORD } });
  const token = (await lastLink(page)).split('#token=')[1]!;
  await page.request.post('/v1/auth/verify', { data: { token } });
  await page.goto('/sign-in?next=%2F%2Fevil.example%2Fx');
  await page.getByLabel(/E-mail address/).fill('r@example.org');
  await page.getByLabel(/^Password/).fill(PASSWORD);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page).toHaveURL(/^http:\/\/localhost:\d+\/$/);
});

test.describe('360 px', () => {
  test.use({ viewport: { width: 360, height: 800 } });
  test('the sign-in and register forms fit without horizontal scrolling', async ({ page }) => {
    await accountsMode(page);
    for (const path of ['/sign-in', '/register', '/']) {
      await page.goto(path);
      await page.waitForLoadState('networkidle');
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      expect(overflow, path).toBeLessThanOrEqual(1);
    }
  });
});
