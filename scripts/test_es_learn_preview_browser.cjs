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
        assert.equal(await page.getByRole("link", {name: "Guía de escucha", exact: true}).getAttribute("href"), "https://ocfproject.org/listening/");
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
