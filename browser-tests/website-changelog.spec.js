const { test, expect } = require('@playwright/test');

test('the website changelog is discoverable from normal pages and lists dated updates newest first', async ({ page, request }) => {
  for (const path of ['/', '/functions/OCF-FND-004/']) {
    await page.goto(path);
    const footerLink = page.getByRole('contentinfo').getByRole('link', { name: 'Website changelog', exact: true });
    await footerLink.focus();
    await page.keyboard.press('Enter');
    await expect(page).toHaveURL(/\/changelog\/$/);
    await expect(page.getByRole('heading', { name: 'Website changelog', level: 1 })).toBeVisible();
  }

  const article = page.getByRole('main').locator('article');
  const titles = await article.getByRole('heading', { level: 2 }).allTextContents();
  expect(titles.length).toBeGreaterThanOrEqual(6);
  const dates = titles.map(title => {
    const [date, heading] = title.split(': ', 2);
    expect(heading).toBeTruthy();
    return Date.parse(date + ' UTC');
  });
  expect(dates.every(Number.isFinite)).toBe(true);
  expect(dates).toEqual([...dates].sort((a, b) => b - a));
  expect(titles).toEqual(expect.arrayContaining([
    'December 6, 2026: App installation and project source links',
    'December 5, 2026: Android app privacy policy',
    'December 5, 2026: One site backup',
    'November 26, 2026: Learn, glossary, and listening updates',
  ]));
  await expect(article.getByRole('link', { name: 'Android app privacy policy', exact: true }))
    .toHaveAttribute('href', '../privacy/');
  const policy = await request.get('/privacy/');
  expect(policy.ok()).toBe(true);
  expect(await policy.text()).toContain('Open Consciousness Functions Android app privacy policy');
  for (const [name, href] of [
    ['glossary', '../learn/glossary/'],
    ['FAQ', '../learn/faq/'],
    ['left/right stereo check', '../listening/#stereo-test'],
    ['Energy Ball guide', '../functions/OCF-EXP-007/'],
  ]) {
    await expect(article.getByRole('link', { name, exact: true })).toHaveAttribute('href', href);
    const response = await request.get(href.replace(/^\.\./, '').split('#')[0]);
    expect(response.ok()).toBe(true);
  }
  await expect(article.getByRole('heading', { name: /Smart Play$/ })).toBeVisible();
  await page.goto('/listening/');
  await expect(page.getByRole('heading', { name: 'How do I move my settings to another browser?', exact: true })).toBeVisible();
  await expect(page.getByRole('main')).toContainText('Older site-settings, Smart Play, and saved-items JSON files still work');
  await page.goto('/changelog/');
  await expect(article.getByRole('link', { name: 'published audio release notes' }))
    .toHaveAttribute('href', 'https://github.com/ocfproject-org/open-consciousness-functions-audio/releases');

  const sitemap = await request.get('/sitemap.xml');
  expect(sitemap.ok()).toBe(true);
  expect(await sitemap.text()).toContain('<loc>https://ocfproject.org/changelog/</loc>');

  for (const width of [375, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    await expect(page.getByRole('heading', { name: 'Website changelog', level: 1 })).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  }
});
