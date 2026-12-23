const { test, expect } = require('@playwright/test');

const PINNED_PREVIEW_VERSION = { android: '238', linux: '238', windows: '238', iphone: '238' };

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
    const releaseRoot = 'https://github.com/ocfproject-org/ocf-app/releases';
    await expect(main.getByRole('link', { name: 'Browse all GitHub releases' }))
      .toHaveAttribute('href', releaseRoot);
    for (const [name, suffix, platform, anchor] of [
      ['Download the signed Android APK', 'android_arm64.apk', 'android', 'android'],
      ['Download the Linux DEB', 'linux_amd64.deb', 'linux', 'linux'],
      ['Download the Windows portable ZIP', 'windows-x64.zip', 'windows', 'windows'],
      ['Download the iPhone and iPad IPA', 'iphoneos_arm64_personal-signing.ipa', 'iphone', 'iphone-and-ipad'],
    ]) {
      await expect(main.locator(`h2#${anchor}`)).toBeVisible();
      const version = PINNED_PREVIEW_VERSION[platform];
      const assetRoot = `${releaseRoot}/download/v0.1.0-alpha.${version}`;
      await expect(main.getByRole('link', { name, exact: true }))
        .toHaveAttribute('href', `${assetRoot}/ocf-preview_0.1.0-alpha.${version}_${suffix}`);
      await expect(main.locator(`a[href="${assetRoot}/SHA256SUMS-${platform === 'iphone' ? 'ios' : platform}.txt"]`)).toBeVisible();
      await expect(main.getByRole('link', { name, exact: true }).locator('..')).toContainText(`Alpha.${version}`);
    }
    const androidInstall = main.getByRole('link', { name: 'Download the signed Android APK' }).locator('..');
    await expect(androidInstall).toContainText('allow installs from the browser or file manager');
    await expect(androidInstall).toContainText('install the update over it');
    await expect(main.getByRole('link', { name: 'personal-signing and install instructions' }))
      .toHaveAttribute('href', `${releaseRoot}/download/v0.1.0-alpha.${PINNED_PREVIEW_VERSION.iphone}/INSTALL-iphone.txt`);

    await expect(main).toContainText('separately from the Google Play Closed Alpha');
    await expect(main).toContainText('optional visualizer for audio playing in OCF');
    const linuxEyesOpen = main.locator('h2#linux ~ p').filter({ hasText: 'Linux Preview above includes' });
    await expect(linuxEyesOpen).toContainText('Eyes Open');
    await expect(linuxEyesOpen).toContainText('Now Playing');
    await expect(linuxEyesOpen).toContainText('Visualizer');
    await expect(linuxEyesOpen).toContainText('first use needs an internet connection');
    await expect(linuxEyesOpen).toContainText('offline cache');
    await expect(linuxEyesOpen).toContainText('flash rapidly');
    await expect(main).toContainText('The Windows download does not include Eyes Open.');
    await expect(main).toContainText('No public macOS installer');
    await expect(main).toContainText('no one-tap install in Safari');
    await expect(main).toContainText('Don’t uninstall first.');
    const hrefs = await main.getByRole('link').evaluateAll(links => links.map(link => link.getAttribute('href')));
    expect(hrefs.some(href => /(?:192\.168\.|127\.0\.0\.1|localhost|\/releases\/latest|\.msix$)/i.test(href))).toBe(false);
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
