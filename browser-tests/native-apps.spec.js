const { test, expect } = require('@playwright/test');

for (const width of [375, 1440]) {
  test(`install and contribution guidance is discoverable and accurate at ${width}px`, async ({ page, request }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.goto('/functions/OCF-FND-004/');
    if (width < 768) {
      await page.locator('.mobile-nav > summary').click();
    } else {
      await page.locator('.desktop-nav details > summary').click();
    }
    await page.getByRole('navigation', { name: 'Main navigation' })
      .getByRole('link', { name: 'Install OCF apps', exact: true }).click();
    await expect(page).toHaveURL(/\/native-apps\/$/);

    const main = page.getByRole('main').locator('article');
    await expect(main.getByRole('heading', { level: 1, name: 'Install OCF apps' })).toBeVisible();
    for (const name of ['Android', 'Linux', 'Windows', 'macOS', 'iPhone and iPad']) {
      await expect(main.getByRole('heading', { level: 2, name, exact: true })).toBeVisible();
    }
    await expect(main).toContainText('Closed Alpha on Google Play');
    await expect(main).toContainText('not a public production listing');
    await expect(main.getByRole('link', { name: 'Join the OCF Android Testers group' }))
      .toHaveAttribute('href', 'https://groups.google.com/g/ocf-android-testers');
    await expect(main.getByRole('link', { name: 'opt into the Closed Alpha on Google Play' }))
      .toHaveAttribute('href', 'https://play.google.com/apps/testing/org.ocfproject.ocf');
    await expect(main).toContainText('No public Linux installer');
    await expect(main).toContainText('No public Windows installer');
    await expect(main.getByRole('link', { name: 'build the Linux x86-64 preview from source' })).toHaveAttribute('href', 'https://github.com/ocfproject-org/ocf-app#linux-x86_64');
    await expect(main.getByRole('link', { name: 'Windows x64 preview build instructions' })).toHaveAttribute('href', 'https://github.com/ocfproject-org/ocf-app#windows-x64-preview-path-native-runner-verification-pending');
    await expect(main).toContainText('No public macOS installer');
    await expect(main).toContainText('No public TestFlight or App Store listing');
    const hrefs = await main.getByRole('link').evaluateAll(links => links.map(link => link.getAttribute('href')));
    expect(hrefs).not.toEqual(expect.arrayContaining([expect.stringMatching(/(?:192\.168\.|127\.0\.0\.1|localhost|\.apk$|\.deb$|\.msix$)/i)]));
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);

    await main.getByRole('link', { name: 'get involved', exact: true }).click();
    await expect(page).toHaveURL(/\/get-involved\/#source-code$/);
    await expect(main.getByRole('heading', { level: 2, name: 'Source code' })).toBeVisible();
    for (const [name, repo] of [
      ['OCF native app source', 'ocf-app'],
      ['OCF website source', 'open-consciousness-functions-audio'],
      ['OCF function source', 'open-consciousness-functions'],
    ]) {
      await expect(main.getByRole('link', { name, exact: true })).toHaveAttribute('href', `https://github.com/ocfproject-org/${repo}`);
    }
    await expect(main.getByRole('link', { name: 'Open a native app issue' }))
      .toHaveAttribute('href', 'https://github.com/ocfproject-org/ocf-app/issues');
    await expect(page.getByRole('contentinfo').getByRole('link', { name: 'Install OCF apps', exact: true })).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    const sitemap = await request.get('/sitemap.xml');
    expect(await sitemap.text()).toContain('<loc>https://ocfproject.org/native-apps/</loc>');
  });
}
