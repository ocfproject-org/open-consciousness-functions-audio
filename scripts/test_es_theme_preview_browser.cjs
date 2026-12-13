"use strict";

const assert = require("node:assert/strict");

const spanish = {
  prefix: "_preview-es-learn", first: "start", navigation: "Navegación principal", learn: "Aprende",
  preferences: "Preferencias", close: "Cerrar las preferencias", modes: ["Del sistema", "Claro", "Oscuro", "Negro"],
  aria: label => "Tema de color: " + label + ". Activa este control para cambiarlo."
};

module.exports = async ({browser, origin, width, page, copy = spanish}) => {
  const target = origin + "/" + copy.prefix + "/";
  await page.emulateMedia({colorScheme: "dark"});
  await page.goto(target + copy.first + "/");
  const trigger = page.getByRole("button", {name: copy.preferences, exact: true});
  const dialog = page.getByRole("dialog", {name: copy.preferences});
  const darkSystem = await page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue("--paper"));
  assert.equal(await page.locator("html").getAttribute("data-theme"), null);
  await trigger.click();
  assert.equal(await dialog.locator(":focus").innerText(), copy.close);
  for (const [mode, label] of ["system", "light", "dark", "black"].map((mode, i) => [mode, copy.modes[i]])) {
    const button = dialog.getByRole("button", {name: copy.aria(label), exact: true});
    assert.equal(await button.innerText(), "Tema: " + label);
    assert.equal(await page.locator("html").getAttribute("data-theme"), mode === "system" ? null : mode);
    if (mode !== "black") await button.click();
  }
  assert.equal(await page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue("--paper")).then(s => s.trim()), "#000000");
  await page.keyboard.press("Escape");
  assert.equal(await dialog.isVisible(), false);
  assert.equal(await trigger.evaluate(el => el === document.activeElement), true);
  await page.getByRole("navigation", {name: copy.navigation}).getByRole("link", {name: copy.learn, exact: true}).click();
  assert.equal(await page.locator("html").getAttribute("data-theme"), "black");
  await page.reload();
  assert.equal(await page.locator("html").getAttribute("data-theme"), "black");
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
  await trigger.click();
  await dialog.getByRole("button", {name: copy.aria(copy.modes[3]), exact: true}).click();
  assert.equal(await page.locator("html").getAttribute("data-theme"), null);
  assert.equal(await page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue("--paper")), darkSystem);
  await page.emulateMedia({colorScheme: "light"});
  assert.notEqual(await page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue("--paper")), darkSystem);
  await page.keyboard.press("Escape");

  const noStorage = await browser.newPage({viewport: {width, height: 850}});
  const outside = [];
  try {
    await noStorage.route("**/*", r => {
      if (new URL(r.request().url()).origin === origin) return r.continue();
      outside.push(r.request().url());
      return r.abort();
    });
    await noStorage.addInitScript(() => {
      Storage.prototype.getItem = () => { throw new DOMException("test storage unavailable", "SecurityError"); };
      Storage.prototype.setItem = () => { throw new DOMException("test storage unavailable", "SecurityError"); };
    });
    await noStorage.goto(target + "native-apps/");
    await noStorage.getByRole("button", {name: copy.preferences, exact: true}).click();
    await noStorage.getByRole("button", {name: copy.aria(copy.modes[0]), exact: true}).click();
    assert.equal(await noStorage.locator("html").getAttribute("data-theme"), "light");
    await noStorage.reload();
    assert.equal(await noStorage.locator("html").getAttribute("data-theme"), null);
    assert.deepEqual(outside, []);
  } finally {
    await noStorage.close();
  }
  console.log(width + "px: actual localized preferences dialog, all four modes, keyboard and persistence, blocked-storage and native system theme passed");
};
