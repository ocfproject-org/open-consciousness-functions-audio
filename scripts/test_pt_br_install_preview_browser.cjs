"use strict";
const assert = require("node:assert/strict");
const {readFile} = require("node:fs/promises");
const {createServer} = require("node:http");
const path = require("node:path");
const {chromium} = require("@playwright/test");

async function main() {
  assert.ok(process.argv[2], "Pass the generated private pt-BR output");
  const root = path.resolve(process.argv[2]);
  const server = createServer(async (req, res) => {
    try {
      const pathname = new URL(req.url, "http://127.0.0.1").pathname;
      const filename = path.resolve(root, "." + pathname + (pathname.endsWith("/") ? "index.html" : ""));
      assert.ok(filename.startsWith(root + path.sep));
      const body = await readFile(filename);
      res.writeHead(200, {"Content-Type": filename.endsWith(".css") ? "text/css" : "text/html; charset=utf-8",
        "X-Robots-Tag": "noindex, nofollow, noarchive"});
      res.end(body);
    } catch (_) { res.writeHead(404); res.end(); }
  });
  await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
  const origin = "http://127.0.0.1:" + server.address().port;
  let browser;
  try {
    browser = await chromium.launch({headless: true, ...(process.env.OCF_PREVIEW_CHROMIUM ?
      {executablePath: process.env.OCF_PREVIEW_CHROMIUM} : {})});
    for (const width of [360, 1280]) {
      const page = await browser.newPage({viewport: {width, height: 850}});
      const requests = [];
      await page.route("**/*", route => {
        if (new URL(route.request().url()).origin === origin) return route.continue();
        requests.push(route.request().url()); return route.abort();
      });
      try {
        await page.goto(origin + "/");
        await page.getByRole("link", {name: "Instale os aplicativos de OCF", exact: true}).click();
        assert.equal(await page.locator("html").getAttribute("lang"), "pt-BR");
        const body = page.locator("main");
        await page.keyboard.press("Tab");
        assert.equal(await page.locator(":focus").innerText(), "Pular para o conteúdo");
        await page.keyboard.press("Enter");
        assert.equal(new URL(page.url()).hash, "#main");
        assert.match(await body.innerText(), /biblioteca, as gravações.*continuam em inglês/);
        assert.match(await body.innerText(), /Não desinstale primeiro/);
        assert.match(await body.innerText(), /Não há um download assinado e notarizado/);
        assert.match(await body.innerText(), /não está disponível pelo TestFlight/);
        for (const find of [/android_arm64\.apk$/, /linux_amd64\.deb$/, /windows-x64\.zip$/,
          /iphoneos_arm64_personal-signing\.ipa$/, /SHA256SUMS-iphone\.txt$/]) {
          assert.equal(await body.locator("a[href]").evaluateAll((links, source) =>
            links.filter(a => new RegExp(source).test(a.href)).length, find.source), 1);
        }
        await body.getByRole("link", {name: "política de privacidade do aplicativo para Android"}).click();
        await page.locator("#keeping-and-deleting-data").waitFor();
        assert.equal(await page.locator('nav [aria-current="page"]').innerText(), "Política de privacidade do aplicativo para Android");
        for (const name of ["Android", "iPhone e iPad", "Linux", "macOS", "Windows"]) {
          await page.getByRole("navigation", {name: "Navegação principal"})
            .getByRole("link", {name, exact: true}).click();
          assert.equal(await page.locator("nav [aria-current=page]").innerText(), name);
          assert.match(await page.locator("h1").innerText(), /Configurações de áudio/);
          assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
        }
        if (process.argv.includes("--include-listening-guide")) {
          await page.getByRole("navigation", {name: "Navegação principal"})
            .getByRole("link", {name: "Guia de escuta", exact: true}).click();
          assert.equal(await page.locator("h1").innerText(), "Guia de escuta");
          await page.getByRole("navigation", {name: "Nesta página"}).getByRole("link", {name: "Smart Play", exact: true}).click();
          assert.equal(new URL(page.url()).hash, "#smart-play");
          assert.equal(await page.getByRole("link", {name: "guia e player públicos em inglês"})
            .getAttribute("href"), "https://ocfproject.org/listening/#smart-play");
          await page.addInitScript(() => {
            window.sampleReceipts = [];
            const start = AudioBufferSourceNode.prototype.start;
            AudioBufferSourceNode.prototype.start = function (...args) {
              const peak = channel => this.buffer.getChannelData(channel).reduce((a, v) => Math.max(a, Math.abs(v)), 0);
              window.sampleReceipts.push([peak(0), peak(1)]);
              return start.apply(this, args);
            };
          });
          await page.getByRole("link", {name: "Abrir o teste de áudio estéreo"}).click();
          await page.getByRole("button", {name: "Tocar no canal esquerdo"}).click();
          await page.waitForFunction(() => document.querySelector("[data-test-status]").textContent.includes("esquerdo"));
          await page.getByRole("button", {name: "Tocar no canal direito"}).click();
          await page.waitForFunction(() => document.querySelector("[data-test-status]").textContent.includes("direito"));
          const [[left, noRight], [noLeft, right]] = await page.evaluate(() => sampleReceipts);
          assert.ok(left > 0.03 && right > 0.03);
          assert.equal(noRight, 0);
          assert.equal(noLeft, 0);
          await page.getByRole("button", {name: "Parar o teste"}).click();
          assert.match(await page.locator("[data-test-status]").innerText(), /[Tt]este/);
          assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
          console.log(width + "px: full pt-BR Listening/FAQ, matched Smart Play handoff and genuine stereo separation passed");
        }
        if (process.argv.includes("--include-learn")) {
          const base = origin + "/_preview-pt-br-install/";
          await page.goto(base + "learn/");
          assert.match(await page.locator("main").innerText(), /Ative/);
          for (const [route, count] of [["glossary", 154], ["faq", 118], ["sources", 130], ["history/miranon", 50]]) {
            await page.goto(base + "learn/" + route + "/");
            await page.waitForFunction(count => document.querySelector("[data-learn-status]").textContent === count + " entradas", count);
            assert.equal(await page.locator(".learn-row").count(), count);
            assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
          }
          await page.goto(base + "learn/glossary/");
          for (const query of ["canal de acesso", "condicao receptiva", "condição receptiva"]) {
            await page.locator("[data-learn-query]").fill(query);
            await page.waitForFunction(() => {
              const active = document.querySelector("#access-channel");
              const shown = document.querySelectorAll(".learn-row:not([hidden])").length;
              return !active.hidden && shown > 0 && shown < 154;
            });
          }
          await page.locator("[data-learn-query]").fill("nunca-corresponde-1234");
          await page.locator("[data-learn-empty]").waitFor();
          await page.locator("[data-learn-controls] button[type=reset]").click();
          await page.waitForFunction(() => document.querySelector("[data-learn-status]").textContent === "154 entradas");
          await page.goto(base + "learn/sources/#W77");
          await page.locator("#W77 details[open]").waitFor();
          console.log(width + "px: all five pt-BR Learn routes, full counts, accent-tolerant search, reset and source fragments passed");
        }
        if (process.argv.includes("--include-contribution-guide")) {
          await page.getByRole("navigation", {name: "Navegação principal"}).getByRole("link", {name: "Participe"}).click();
          assert.equal(await page.locator("h1").innerText(), "Participe");
          const feedback = page.locator("#feedback");
          assert.equal(await feedback.locator('a[href^="mailto:"]').count(), 0);
          assert.equal(await feedback.locator('a[href^="https://discord."]').count(), 1);
          await feedback.getByRole("button", {name: "Mostrar link de e-mail"}).click();
          const mail = feedback.locator('a[href^="mailto:"]');
          assert.equal(await mail.count(), 1);
          assert.equal(await mail.evaluate(el => el === document.activeElement), true);
          assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
          await page.getByRole("main").getByRole("link", {name: "Instalar os aplicativos da OCF"}).click();
          assert.match(page.url(), /\/_preview-pt-br-install\/native-apps\/$/);
          console.log(width + "px: complete pt-BR contribution and opt-in feedback passed");
        }
        if (process.argv.includes("--include-theme-preferences")) {
          await require("./test_es_theme_preview_browser.cjs")({
            browser, origin, width, page,
            copy: {
              prefix: "_preview-pt-br-install", first: "native-apps", navigation: "Navegação principal", learn: "Aprenda",
              preferences: "Preferências", close: "Fechar preferências", modes: ["Sistema", "Claro", "Escuro", "Preto"],
              aria: label => "Tema de cores: " + label + ". Ative para mudar."
            }
          });
        }
        assert.deepEqual(requests, []);
        console.log(width + "px: all seven pt-BR private Install, privacy and device routes and exact release links passed");
      } finally { await page.close(); }
    }
  } finally {
    await browser?.close();
    await new Promise(resolve => server.close(resolve));
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
