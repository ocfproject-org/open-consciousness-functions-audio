"use strict";

const assert = require("node:assert/strict");

module.exports = async ({browser, origin, width, page}) => {
  const prefix = origin + "/_preview-es-learn/";
  await page.goto(prefix + "start/");
  await page.addInitScript(() => {
    window.receipts = [];
    const start = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function (...args) {
      const {buffer} = this;
      const peak = n => buffer.getChannelData(n).reduce((p, value) => Math.max(p, Math.abs(value)), 0);
      window.receipts.push({left: peak(0), right: peak(1), duration: buffer.duration, channels: buffer.numberOfChannels});
      return start.apply(this, args);
    };
  });
  await page.getByRole("link", {name: "comprueba el audio izquierdo y derecho"}).click();
  assert.equal(new URL(page.url()).hash, "#stereo-test");
  const status = page.locator("[data-test-status]");
  const left = page.getByRole("button", {name: "Reproducir izquierdo"});
  const right = page.getByRole("button", {name: "Reproducir derecho"});
  const stop = page.getByRole("button", {name: "Detener prueba"});
  const text = value => page.waitForFunction(value => document.querySelector("[data-test-status]").textContent === value, value);
  assert.match(await status.innerText(), /Todo listo/);
  assert.deepEqual(await page.evaluate(() => window.receipts), []);
  await left.click();
  await text("Se reproduce solo el canal izquierdo.");
  assert.equal(await left.getAttribute("aria-pressed"), "true");
  await stop.click();
  await text("Prueba detenida.");
  await left.click();
  await text("Terminó la prueba. Elige un canal para volver a reproducir el tono.");
  await right.click();
  await text("Se reproduce solo el canal derecho.");
  await text("Se reprodujeron los dos tonos. Puedes repetir la prueba cuando quieras.");
  assert.equal(await page.locator("[data-stereo-first-visit]").isVisible(), false);
  const receipts = await page.evaluate(() => window.receipts);
  assert.equal(receipts.length, 3);
  for (const [n, {left, right, duration, channels}] of receipts.entries()) {
    assert.equal(channels, 2);
    assert.ok(Math.abs(duration - 0.8) < 0.002);
    const [active, silent] = n === 2 ? [right, left] : [left, right];
    assert.ok(active > 0.03 && active < 0.041);
    assert.equal(silent, 0);
  }
  await page.goto(prefix + "listening/stereo-check/");
  assert.equal(await page.locator("details[data-stereo-controls]").getAttribute("open"), null);
  await page.locator("#stereo-test-title a").click();
  assert.equal(await page.locator("details[data-stereo-controls]").getAttribute("open"), "");
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
  assert.equal(await page.locator("main ul").last().getByRole("link").count(), 5);
  for (const mode of ["unsupported", "failure", "no-script"]) {
    const other = await browser.newPage({javaScriptEnabled: mode !== "no-script", viewport: {width, height: 850}});
    const outside = [];
    try {
      await other.route("**/*", r => {
        if (new URL(r.request().url()).origin === origin) return r.continue();
        outside.push(r.request().url());
        return r.abort();
      });
      if (mode === "unsupported") await other.addInitScript(() => {
        delete window.AudioContext;
        delete window.webkitAudioContext;
      });
      if (mode === "failure") await other.addInitScript(() => {
        AudioContext.prototype.resume = () => Promise.reject(new Error("test denied"));
      });
      await other.goto(prefix + "listening/stereo-check/");
      if (mode === "failure") await other.getByRole("button", {name: "Reproducir izquierdo"}).click();
      if (mode === "unsupported") {
        assert.match(await other.locator("[data-test-status]").innerText(), /no admite la prueba/);
        assert.equal(await other.getByRole("button", {name: "Reproducir izquierdo"}).isDisabled(), true);
      }
      if (mode === "failure") assert.match(await other.locator("[data-test-status]").innerText(), /No se pudo iniciar/);
      if (mode === "no-script") {
        assert.match(await other.locator("[data-no-script-note]").innerText(), /requiere JavaScript/);
        assert.equal(await other.locator(".stereo-controls").isVisible(), false);
        assert.equal(await other.locator("main ul").last().getByRole("link").count(), 5);
      }
      assert.deepEqual(outside, []);
    } finally {
      await other.close();
    }
  }
  console.log(width + "px: Spanish stereo routes, real WebAudio samples, stop, completion after reload, unsupported/failure, and no-script path passed");
};
