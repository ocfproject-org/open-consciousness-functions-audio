const {test, expect} = require('@playwright/test');
const {stagedSource} = require('../scripts/staged_browse_client.cjs');

for (const width of [360, 1280]) {
  test(`Spanish guide cues respect exact English recording identity at ${width}px`, async ({page}) => {
    await page.setViewportSize({width, height: 850});
    const id = 'OCF-BOD-010';
    const pin = await page.request.get('/assets/data/learning.json').then(r => r.text());
    const browse = await page.request.get('/browse-catalog.json').then(r => r.text());
    const details = '/functions/' + id + '/';
    const captureTranscripts = () => page.locator('[href*="/transcripts/"]').evaluateAll(
      links => links.map(link => link.getAttribute('href')));
    await page.goto(details);
    const transcripts = await captureTranscripts();
    expect(transcripts.length).toBeGreaterThan(0);
    const learned = page.locator('.learned-panel').getByRole('button', {name: /^Learned:/});
    await learned.click();
    await page.locator('#mark-learned-dialog').getByRole('button', {name: 'Save learned version'}).click();
    await expect(learned).toHaveAttribute('aria-pressed', 'true');
    const records = () => page.evaluate(() => Object.keys(localStorage)
      .filter(k => k.startsWith('ocf-learned:v1:record:')).sort()
      .map(k => [k, localStorage.getItem(k)]));
    const persisted = await records();
    expect(persisted).toHaveLength(1);

    const input = page.locator('#search');
    const first = page.locator('.session-card:visible').first();
    const identity = () => first.evaluate(card => ({
      title: card.querySelector('h3').textContent,
      id: card.dataset.functionId,
      edition: card.dataset.edition,
      metadata: card.querySelector('.session-meta').textContent,
      link: card.querySelector('h3 a').getAttribute('href'),
      player: [...card.querySelectorAll('.show-player')].map(button => button.getAttribute('aria-label')),
      files: [...card.querySelectorAll('a[href]')].map(a => a.getAttribute('href')),
    }));
    const playback = () => first.locator('audio').evaluate(audio => ({
      url: audio.getAttribute('src'), identity: audio.dataset.learnedRecording,
      locale: audio.dataset.sessionLocale,
    }));
    await page.goto('/functions/');
    await expect(input).toBeEnabled();
    await input.fill('Nutricia');
    await expect(first.locator('h3')).toHaveText('Nutricia');
    await expect(first.locator('.session-cues')).toContainText('Spoken cue:');
    const before = await identity();
    await first.getByRole('button', {name: /Show player for Nutricia/}).click();
    const audio = await playback();
    expect(audio.locale).toBe('en-US');

    for (const name of ['app.js', 'docs.js']) {
      await page.route(url => url.pathname.endsWith('/assets/js/' + name), route =>
        route.fulfill({status: 200, contentType: 'application/javascript', body: stagedSource(name)}));
    }
    await page.route('**/documentation-index.json', async route => {
      const response = await route.fetch();
      const body = await response.json();
      // Synthetic guide data only: recording, receipt, transcripts and asset metadata remain exact.
      body.locale = 'es';
      const target = body.functions.find(row => row.function_id === id);
      target.title = 'Concentración';
      target.cues = ['Activa Nutrición Precisa'];
      const rival = body.functions.find(row => row.function_id === 'OCF-BOD-011');
      rival.description += ' concentracion activa nutricion precisa';
      await route.fulfill({response, json: body});
    });
    await page.goto('/functions/');
    await expect(input).toBeEnabled();
    for (const query of ['concentracion', 'Concentracio\u0301n', 'Activa Nutricion Precisa', 'Activa Nutrición Precisa']) {
      await input.fill(query);
      await expect(first.locator('h3')).toHaveText('Nutricia');
      await expect(first.locator('.session-cues')).toHaveText('Guide cue (es): Activa Nutrición Precisa');
      expect(await identity()).toEqual(before);
      expect(await records()).toEqual(persisted);
    }
    const language = page.locator('#language-filter');
    // Real current catalog is single-audio-locale and may omit the control.
    if (await language.count()) await language.selectOption('en-US');
    await expect(first.locator('h3')).toHaveText('Nutricia');
    await expect(language.locator('option[value="es"]')).toHaveCount(0);
    if (!(await first.locator('audio').count())) {
      await first.getByRole('button', {name: /Show player for Nutricia/}).click();
    }
    expect(await playback()).toEqual(audio);
    await page.goto(details);
    expect(await captureTranscripts()).toEqual(transcripts);
    expect(await records()).toEqual(persisted);
    expect(await page.request.get('/assets/data/learning.json').then(r => r.text())).toBe(pin);
    expect(await page.request.get('/browse-catalog.json').then(r => r.text())).toBe(browse);
  });
}
