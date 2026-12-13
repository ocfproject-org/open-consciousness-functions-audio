"use strict";
const assert = require("node:assert/strict");
const {readFile, stat} = require("node:fs/promises");
const {createServer} = require("node:http");
const path = require("node:path");
const {chromium} = require("@playwright/test");

async function main() {
  const root = path.resolve(process.argv[2] || "");
  assert.ok(process.argv[2], "Pass the generated private Spanish Learn output");
  await stat(path.join(root, "_preview-es-learn", "learn", "index.html"));
  const server = createServer(async (req, res) => {
    try {
      const requested = new URL(req.url, "http://127.0.0.1").pathname;
      const filename = path.resolve(root, "." + requested + (requested.endsWith("/") ? "index.html" : ""));
      if (!filename.startsWith(root + path.sep)) throw new Error("outside preview");
      const contentType = filename.endsWith(".css") ? "text/css"
        : filename.endsWith(".js") ? "application/javascript" : "text/html; charset=utf-8";
      const body = await readFile(filename);
      res.writeHead(200, {"Content-Type": contentType, "X-Robots-Tag": "noindex, nofollow, noarchive"});
      res.end(body);
    } catch (_) {
      res.writeHead(404);
      res.end();
    }
  });
  await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
  const origin = "http://127.0.0.1:" + server.address().port;
  let browser;
  try {
    browser = await chromium.launch({
      headless: true,
      ...(process.env.OCF_PREVIEW_CHROMIUM ? {executablePath: process.env.OCF_PREVIEW_CHROMIUM} : {}),
    });
    for (const width of [360, 1280]) {
      const page = await browser.newPage({viewport: {width, height: 850}});
      const outside = [];
      const errors = [];
      page.on("pageerror", e => errors.push(String(e)));
      await page.route("**/*", route => {
        if (new URL(route.request().url()).origin === origin) return route.continue();
        outside.push(route.request().url());
        return route.abort();
      });
      try {
        const open = slug => page.goto(origin + "/_preview-es-learn/learn/" + slug);
        await open("");
        assert.equal(await page.locator("html").getAttribute("lang"), "es");
        assert.match(await page.locator("body").innerText(), /sitio público no ha cambiado.*Activa/s);
        assert.equal(await page.getByRole("navigation", {name: "Páginas de aprendizaje"}).getByRole("link").count(), 5);
        const hasGuide = process.argv.includes("--include-listening-guide");
        const hasContribution = process.argv.includes("--include-contribution-guide");
        const hasPrivacy = process.argv.includes("--include-android-privacy-guide");
        const help = page.locator("main #main").getByRole("link", {name: "Guía de escucha", exact: true});
        assert.equal(await help.getAttribute("href"), hasGuide ? "../listening/" : "https://ocfproject.org/listening/");
        await open("glossary/");
        const search = page.getByRole("searchbox", {name: "Buscar: glosario"});
        await search.waitFor();
        assert.equal(await page.locator("[data-learn-status]").textContent(), "154 entradas");
        await search.fill("canal de acceso");
        assert.equal(await page.locator("[data-learn-status]").textContent(), "9 entradas");
        await search.fill("condicion receptiva refuerza adelante");
        assert.equal(await page.locator("[data-learn-status]").textContent(), "1 entrada");
        assert.equal(await page.locator(".learn-row:not([hidden])").count(), 1);
        await search.fill("suenos");
        assert.ok(await page.locator(".learn-row:not([hidden])").count() > 0);
        await search.fill("no-coincide-999");
        assert.match(await page.locator("[data-learn-empty]").innerText(), /No hay coincidencias/);
        await page.getByRole("button", {name: "Restablecer"}).click();
        await page.waitForFunction(() => document.querySelector("[data-learn-status]").textContent === "154 entradas");
        await open("sources/#W77");
        await page.waitForSelector("#W77 details[open]");
        assert.equal(await page.locator(".learn-row").count(), 130);
        await open("faq/");
        assert.equal(await page.locator(".learn-row").count(), 118);
        await open("history/miranon/");
        assert.equal(await page.locator(".learn-row").count(), 50);
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
        if (process.argv.includes("--include-onboarding")) {
          const base = origin + "/_preview-es-learn/";
          await page.goto(base + "start/");
          const nav = page.getByRole("navigation", {name: "Navegación principal"});
          assert.equal(await nav.getByRole("link").count(), 9 + Number(hasGuide) + Number(hasContribution) + Number(hasPrivacy));
          await page.keyboard.press("Tab");
          assert.equal(await page.locator(":focus").innerText(), "Ir al contenido");
          await page.keyboard.press("Enter");
          assert.equal(new URL(page.url()).hash, "#main");
          await nav.getByRole("link", {name: "Instala las aplicaciones de OCF", exact: true}).click();
          assert.equal(await page.locator("h1").innerText(), "Instala las aplicaciones de OCF");
          await page.locator("#keep-your-data-when-updating").waitFor();
          assert.match(await page.getByRole("link", {name: "Descarga el APK firmado para Android"}).getAttribute("href"), /github\.com.*android_arm64\.apk$/);
          assert.match(await page.getByRole("link", {name: "Descarga el IPA para iPhone y iPad"}).getAttribute("href"), /github\.com.*personal-signing\.ipa$/);
          assert.match(await page.locator("body").innerText(), /No desinstales primero/);
          for (const name of ["Android", "iPhone y iPad", "Linux", "macOS", "Windows"]) {
            await nav.getByRole("link", {name, exact: true}).click();
            assert.match(await page.locator("h1").innerText(), /Ajustes de audio/);
            assert.equal(await page.locator("nav [aria-current=page]").innerText(), name);
            assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
          }
          await nav.getByRole("link", {name: "Cómo funciona OCF", exact: true}).click();
          await page.locator("#what-a-typical-function-session-looks-like").waitFor();
          await nav.getByRole("link", {name: "Aprende", exact: true}).click();
          assert.ok(new URL(page.url()).pathname.endsWith("/learn/"));
          console.log(width + "px: eight Spanish onboarding routes, keyboard skip, section IDs, install links and responsive navigation passed");
        }
        if (process.argv.includes("--include-stereo-check")) {
          await require("./test_es_stereo_preview_browser.cjs")({browser, origin, width, page});
        }
        if (process.argv.includes("--include-theme-preferences")) {
          await require("./test_es_theme_preview_browser.cjs")({browser, origin, width, page});
        }
        if (hasGuide) {
          await page.goto(origin + "/_preview-es-learn/start/");
          await page.getByRole("navigation", {name: "Navegación principal"})
            .getByRole("link", {name: "Guía de escucha", exact: true}).click();
          assert.equal(await page.locator("h1").innerText(), "Guía de escucha");
          const toc = page.getByRole("navigation", {name: "En esta página"});
          await toc.getByRole("link", {name: "Smart Play", exact: true}).click();
          assert.equal(new URL(page.url()).hash, "#smart-play");
          await page.locator("#what-if-a-smart-play-selection-doesn-t-play").waitFor();
          await page.locator("#a-comfortable-environment").count().then(n => assert.equal(n, 1));
          await page.locator("#device-specific-setup").waitFor();
          await page.locator("main #main").getByRole("link", {name: "Linux", exact: true}).click();
          assert.match(await page.locator("h1").innerText(), /Ajustes de audio en Linux/);
          await page.getByRole("navigation", {name: "Navegación principal"})
            .getByRole("link", {name: "Guía de escucha", exact: true}).click();
          await page.getByRole("link", {name: "Abrir la prueba de audio estéreo"}).click();
          assert.ok(new URL(page.url()).pathname.endsWith("/listening/stereo-check/"));
          assert.equal(await page.locator("audio").count(), 0);
          assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
          console.log(width + "px: complete Spanish Listening Guide, anchor navigation, device guide and real stereo handoff passed");
        }
        if (hasContribution) {
          await page.goto(origin + "/_preview-es-learn/native-apps/");
          await page.getByRole("navigation", {name: "Navegación principal"})
            .getByRole("link", {name: "Participa", exact: true}).click();
          assert.equal(await page.locator("h1").innerText(), "Participa");
          const feedback = page.locator("#feedback");
          assert.equal(await feedback.locator('[href^="mailto:"]').count(), 0);
          assert.match(await feedback.getByRole("link", {name: "Únete al Discord de la comunidad de OCF", exact: true})
            .getAttribute("href"), /^https:\/\/discord\./);
          await feedback.getByRole("button", {name: "Mostrar el enlace de correo"}).click();
          const mail = feedback.getByRole("link", {name: "feedback@ocfproject.org"});
          assert.equal(await mail.getAttribute("href"), "mailto:feedback@ocfproject.org");
          assert.equal(await mail.evaluate(a => a === document.activeElement), true);
          assert.equal(await feedback.locator("[data-no-script-note]").isVisible(), false);
          const disabledJs = await browser.newPage({javaScriptEnabled: false, viewport: {width, height: 850}});
          try {
            await disabledJs.goto(origin + "/_preview-es-learn/get-involved/#feedback");
            assert.match(await disabledJs.locator("#feedback [data-no-script-note]").innerText(), /sustituye/);
            assert.equal(await disabledJs.locator('#feedback [href^="mailto:"]').count(), 0);
            assert.equal(await disabledJs.locator("#feedback [data-feedback-reveal]").isVisible(), false);
          } finally { await disabledJs.close(); }
          assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
          console.log(width + "px: Spanish contribution routes and explicit local email reveal passed");
        }
        if (hasPrivacy) {
          await page.goto(origin + "/_preview-es-learn/native-apps/");
          await page.locator("main #main").getByRole("link", {name: "política de privacidad de la aplicación para Android"})
            .click();
          assert.ok(new URL(page.url()).pathname.endsWith("/privacy/"));
          assert.match(await page.locator("h1").innerText(), /Política de privacidad.*Android/);
          for (const id of ["information-used-on-your-device", "downloads-and-file-sharing", "keeping-and-deleting-data"]) {
            await page.locator("#" + id).waitFor();
          }
          const body = await page.locator("main #main").innerText();
          for (const token of ["dirección IP", "Android Health Connect", "ocf-app@ocfproject.org"]) assert.ok(body.includes(token));
          assert.equal(await page.locator('main #main [href^="mailto:"]').count(), 0);
          assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
          console.log(width + "px: complete Android privacy policy, real install handoff and original sections passed");
        }
        assert.deepEqual(outside, []);
        assert.deepEqual(errors, []);
        console.log(width + "px: five Spanish Learn routes, local search/count/reset, stable source anchor, and no off-origin requests passed");
      } finally {
        await page.close();
      }
    }
  } finally {
    await browser?.close();
    await new Promise(resolve => server.close(resolve));
  }
}

main().catch(err => { console.error(err); process.exitCode = 1; });
