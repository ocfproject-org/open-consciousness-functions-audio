const { test, expect } = require('@playwright/test');

const PINNED_PREVIEW_VERSION = '245';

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
    const version = PINNED_PREVIEW_VERSION;
    const tag = `v0.1.0-alpha.${version}`;
    const assetRoot = `${releaseRoot}/download/${tag}`;
    const stem = `ocf-preview_0.1.0-alpha.${version}`;
    const android = `${stem}_android_arm64-x64.apk`;
    const linux = `${stem}_linux_amd64.deb`;
    const windowsZip = `${stem}_windows-x64.zip`;
    const windowsSetup = `${stem}_windows-x64-setup.exe`;
    const iphone = `ocf-${tag}-iphone-arm64-personal-signing.ipa`;
    for (const [name, asset, checksum, checksumLabel, anchor, inlineVersion] of [
      ['Download the signed Android APK', android, `${android}.sha256`, 'SHA-256 checksum', 'android', true],
      ['Download the Linux DEB', linux, 'SHA256SUMS-linux.txt', 'SHA-256 checksum', 'linux', true],
      ['Download the Windows portable ZIP', windowsZip, 'SHA256SUMS-windows.txt', 'SHA-256 checksum', 'windows', true],
      ['Download the unsigned Windows Setup EXE', windowsSetup, `${windowsSetup}.sha256`, 'Setup checksum', 'windows', false],
      ['Download the unsigned iPhone and iPad IPA', iphone, `${iphone}.sha256`, 'SHA-256 checksum', 'iphone-and-ipad', true],
    ]) {
      await expect(main.locator(`h2#${anchor}`)).toBeVisible();
      const link = main.getByRole('link', { name, exact: true });
      await expect(link).toBeVisible();
      await expect(link).toHaveAttribute('href', `${assetRoot}/${asset}`);
      const row = link.locator('..');
      await expect(row.getByRole('link', { name: checksumLabel, exact: true }))
        .toHaveAttribute('href', `${assetRoot}/${checksum}`);
      if (inlineVersion) {
        await expect(row).toContainText(`Alpha.${version}`);
      }
    }
    const androidInstall = main.getByRole('link', { name: 'Download the signed Android APK' }).locator('..');
    await expect(androidInstall).toContainText('allow installs from the browser or file manager');
    await expect(androidInstall).toContainText('install the update over it');
    const iphoneInstall = main.getByRole('link', { name: 'Download the unsigned iPhone and iPad IPA' }).locator('..');
    await expect(iphoneInstall.getByRole('link', { name: 'SideStore', exact: true }))
      .toHaveAttribute('href', 'https://docs.sidestore.io/docs/installation');
    await expect(main).toContainText('Use the same Apple account, signing tool, and app identity.');
    await expect(main).toContainText('If your signing tool can’t update the existing app in place, stop rather than uninstalling it.');

    await expect(main).toContainText('separately from the Google Play Closed Alpha');
    await expect(main).toContainText('The Windows download does not include Eyes Open.');
    await expect(main).toContainText('No public macOS installer');
    await expect(main).toContainText('no one-tap install in Safari');
    await expect(main).toContainText('Don’t uninstall first.');
    const hrefs = await main.getByRole('link').evaluateAll(links => links.map(link => link.getAttribute('href')));
    expect(hrefs.filter(href => href?.startsWith(`${releaseRoot}/download/`))).toHaveLength(10);
    expect(hrefs.filter(href => href?.startsWith(`${releaseRoot}/download/`)).every(href => href.startsWith(`${assetRoot}/`))).toBe(true);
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
