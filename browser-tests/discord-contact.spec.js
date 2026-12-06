const { test, expect } = require('@playwright/test');

const invite = 'https://discord.gg/kxW8bKbqr';

for (const width of [375, 1440]) {
  test(`community Discord is a direct, optional contact link at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    const discordRequests = [];
    await page.route(/https:\/\/discord\.gg\//, async route => {
      discordRequests.push(route.request().url());
      await route.fulfill({ contentType: 'text/plain', body: 'Discord invite' });
    });
    await page.goto('/');
    const footer = page.getByRole('contentinfo');
    await expect(footer.getByRole('link', { name: 'OCF Community Discord', exact: true }))
      .toHaveAttribute('href', invite);
    await footer.getByRole('link', { name: 'Feedback', exact: true }).click();
    await expect(page).toHaveURL(/\/get-involved\/#feedback$/);
    const feedback = page.locator('#feedback');
    const callout = feedback.getByRole('link', { name: 'Join the OCF Community Discord' });
    await expect(callout).toBeVisible();
    await expect(callout).toHaveAttribute('href', invite);
    await expect(feedback.getByRole('button', { name: 'Show email link' })).toBeVisible();
    await expect(feedback.getByRole('link', { name: 'open a website issue on GitHub' })).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    expect(discordRequests).toEqual([]);
    await callout.click();
    await expect(page).toHaveURL(invite);
    expect(discordRequests).toEqual([invite]);
  });
}
