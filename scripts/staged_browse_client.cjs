// Explicit locale-fixture compiler. Never imported by the Pages build.
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const bindings = require("./staged_browse_bindings.json");

function stagedSource(name) {
  assert.ok(Object.hasOwn(bindings, name), "unknown staged catalog client");
  const original = fs.readFileSync(path.join(__dirname, "../site/assets/js", name), "utf8").replace(/\r\n/g, "\n");
  let content = original;
  for (const [before, after] of bindings[name]) {
    assert.equal(content.split(before).length, 2, "staged catalog source drift: " + name);
    content = content.replace(before, () => after);
  }
  return content;
}

function stagedModule(name) {
  const output = {exports: {}};
  const scopedRequire = target => target === "./docs.js" ? stagedModule("docs.js") : require(target);
  new Function("module", "require", stagedSource(name))(output, scopedRequire);
  return output.exports;
}

module.exports = {stagedSource, stagedModule};
