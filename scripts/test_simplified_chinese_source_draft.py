"""Verify source-only zh-Hans coverage, without generating or enabling public routes."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import re
import subprocess
import unittest

from preview_es_learn import DATA, load_projection
from review_native_installer_links import PLATFORMS, names

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "docs/localization/drafts/zh-Hans"
FR = DRAFT.parent / "fr"
UI = DRAFT / "staging-ui"
FR_UI = FR / "staging-ui"


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def tokens(s):
    return Counter(re.findall(r"\$\{[^}]+\}|\{[^{}]+\}", s))


def text(s):
    return isinstance(s, str) and bool(s.strip())


def zh_name(name):
    return name.replace("fr-", "zh-Hans-").replace("routine-fr-", "routine-zh-Hans-")


class WebsiteSimplifiedChineseSourceDraftTest(unittest.TestCase):
    def test_complete_learn_projection(self):
        _, coverage, _, _, render = load_projection(DATA, DRAFT, locale="zh-Hans")
        self.assertEqual(coverage, {"concepts": 154, "faq": 95, "practical_tips": 23,
                                    "miranon_levels": 50, "sources": 130})
        self.assertEqual(len(render()), 5)

    def test_static_and_runtime_source_identity(self):
        receipt = read(UI / "source-receipt.json")
        self.assertEqual(receipt["schema"], 1)
        self.assertEqual(sum(v["rows"] for v in receipt["tables"].values()), 564)
        for name, record in receipt["tables"].items():
            rows = [line.split("\t", 1) for line in (UI / name).read_text(
                encoding="utf-8").splitlines() if line]
            self.assertEqual(len(rows), record["rows"])
            self.assertTrue(all(len(row) == 2 and text(row[1]) for row in rows), name)
            source = "\n".join(row[0] for row in rows) + "\n"
            self.assertEqual(hashlib.sha256(source.encode()).hexdigest(),
                             record["sourceColumnSha256"], name)
        editorial = read(UI / "zh-Hans-editorial-residue-source.json")["entries"]
        self.assertEqual(len(editorial), 23)
        for key, row in editorial.items():
            self.assertEqual(hashlib.sha256(row["source"].encode()).hexdigest()[:12], key)
            self.assertTrue(text(row["translation"]))
        smart = read(UI / "zh-Hans-smart-play-ui.json")
        self.assertEqual(list(smart), receipt["smartPlayKeys"])
        trans = read(UI / "zh-Hans-transcript-ui.json")
        self.assertEqual(list(trans["sections"]), receipt["transcriptSections"])
        self.assertEqual(trans["recording_guide_url"],
                         read(FR_UI / "fr-transcript-ui.json")["recording_guide_url"])
        for k, v in receipt["technicalCategories"].items():
            self.assertEqual(list(read(UI / "zh-Hans-guide-technical.json")[k]), v)
        affirm = read(UI / "zh-Hans-affirmation-display.json")["zh-Hans"]
        self.assertEqual(list(affirm["messages"]), receipt["affirmationMessageKeys"])
        self.assertEqual(list(affirm["categories"]), receipt["affirmationCategoryIds"])
        for source, translated in affirm["messages"].items():
            self.assertTrue(text(translated))
            self.assertEqual(tokens(source), tokens(translated), source)
        self.assertTrue(all(text(s) for s in smart.values()))
        for name in ("fr-live-route-ui-worklist.json", "fr-website-runtime-literal-inventory.json"):
            old = read(FR_UI / name)
            new = read(UI / zh_name(name))
            self.assertEqual(new["locale"], "zh-Hans")
            self.assertEqual(len(old["units"]), len(new["units"]))
            for a, b in zip(old["units"], new["units"]):
                self.assertEqual({k: v for k, v in a.items() if k not in ("translation", "disposition")},
                                 {k: v for k, v in b.items() if k not in ("translation", "disposition")})
                self.assertEqual(a["translation"] is None, b["translation"] is None)
                if b["translation"] is not None:
                    self.assertTrue(text(b["translation"]))
                    self.assertEqual(tokens(b["source"]), tokens(b["translation"]))

    def test_aggregate_messages(self):
        units = read(UI / "zh-Hans-ui-source-units.json")["units"]
        self.assertEqual([u["id"] for u in units], list(range(1, 1082)))
        self.assertEqual(len({u["source"] for u in units}), 1081)
        for unit in units:
            self.assertTrue(text(unit["translation"]), unit["id"])
            self.assertTrue(unit["contexts"], unit["id"])
            self.assertEqual(tokens(unit["source"]), tokens(unit["translation"]), unit["id"])
        for p in FR.glob("*messages.json"):
            old, new = read(p), read(DRAFT / p.name)
            self.assertEqual(new["locale"], "zh-Hans")
            for k, v in old.get("messages", {}).items():
                self.assertEqual(v[0], new["messages"][k][0], k)
                self.assertTrue(text(new["messages"][k][1]), k)
                self.assertEqual(tokens(v[0]), tokens(new["messages"][k][1]), k)
            for path, groups in old.get("sources", {}).items():
                self.assertEqual(groups["messages"].keys(), new["sources"][path]["messages"].keys())
                for k, v in groups["messages"].items():
                    t = new["sources"][path]["messages"][k]
                    self.assertEqual(v[0], t[0], k)
                    self.assertTrue(text(t[1]), k)
                    self.assertEqual(tokens(v[0]), tokens(t[1]), k)

    def test_original_affirmations_and_historical_cues(self):
        loc = ROOT / "docs/localization"
        source_file = "site/assets/js/affirmations-data.js"
        source = subprocess.check_output(["git", "show", "HEAD:" + source_file], cwd=ROOT)
        self.assertEqual((ROOT / source_file).read_bytes().replace(b"\r\n", b"\n"), source)
        digest = hashlib.sha1(b"blob " + str(len(source)).encode() + b"\0" + source).hexdigest()
        zh = read(loc / "affirmations-drafts/zh-Hans.json")
        self.assertEqual(zh["status"], "draft-not-enabled")
        self.assertEqual(zh["sourceGitBlob"], digest)
        self.assertEqual(len(zh["entries"]), 783)
        self.assertEqual(sum(k.startswith("public:") for k in zh["entries"]), 747)
        self.assertTrue(all(text(v) for v in zh["entries"].values()))
        for locale in ("es", "pt-BR", "fr"):
            prior = read(loc / f"affirmations-drafts/{locale}.json")
            self.assertEqual(prior["sourceGitBlob"], digest)
            self.assertEqual(set(prior["entries"]), set(zh["entries"]))
        old = read(FR / "historical-morning-cues-candidate.json")
        new = read(DRAFT / "historical-morning-cues-candidate.json")
        self.assertEqual(set(old["rows"]), set(new["rows"]))
        self.assertEqual(len(new["rows"]), 65)
        self.assertEqual({k: v for k, v in new["conventions"].items() if k != "zh-Hans"},
                         old["conventions"])
        self.assertEqual(new["conventions"]["zh-Hans"]["prefix"], "启动")
        for ident, row in new["rows"].items():
            self.assertEqual({k: v for k, v in row.items() if k != "zh-Hans"}, old["rows"][ident])
            self.assertTrue(text(row["zh-Hans"]["title"]))
            self.assertTrue(row["zh-Hans"]["cue"].startswith("启动"))
        self.assertEqual({k: v for k, v in new.items() if k not in ("rows", "conventions")},
                         {k: v for k, v in old.items() if k not in ("rows", "conventions")})

    def test_static_article_links_and_existing_locale_state(self):
        expected = {p.relative_to(FR) for p in FR.rglob("*.md")
                    if p.name not in ("README.md", "rehearsal.md")}
        actual = {p.relative_to(DRAFT) for p in DRAFT.rglob("*.md") if p.name != "README.md"}
        self.assertEqual(actual, expected)
        for item in expected:
            pattern = r"\]\(([^)]+)\)"
            current = re.findall(pattern, (FR / item).read_text(encoding="utf-8"))
            draft = re.findall(pattern, (DRAFT / item).read_text(encoding="utf-8"))
            if item.as_posix() == "native-apps.md":
                # The inactive Chinese source remains frozen at the reviewed .288
                # installer destinations; ordinary site releases must not rewrite it.
                # Reconcile this pin only in the separate Chinese admission review.
                raw = (DRAFT / item).read_bytes().replace(b"\r\n", b"\n")
                self.assertEqual(hashlib.sha256(raw).hexdigest(),
                                 "57888d7ffc3ff9b548a236e0f6e103c707268301de464b01871bf9655ddace62")
                # The French text payload source and public installers are now
                # independently pinned. Match each exact package/checksum pair,
                # including releases whose platform versions differ.
                pins = read(ROOT / "docs/localization/native-apps-release-pins.json")
                self.assertEqual(set(pins), set(PLATFORMS))
                affected = {}
                root = "https://github.com/ocfproject-org/ocf-app/releases/download/"
                for platform, version in pins.items():
                    if platform == "iphone-ipa":
                        continue
                    self.assertIs(type(version), int)
                    self.assertGreaterEqual(version, 288)
                    for published, frozen in zip(names(platform, version), names(platform, 288)):
                        url = f"{root}v0.1.0-alpha.{version}/{published}"
                        self.assertEqual(current.count(url), 1, platform)
                        if platform == "android-armv7":
                            # ARMv7 was admitted after the frozen Chinese source.
                            # Allow only its exact pinned pair; keep that source unchanged.
                            self.assertNotIn(url, draft)
                            current.remove(url)
                        else:
                            affected[url] = f"{root}v0.1.0-alpha.288/{frozen}"
                self.assertEqual(len(affected), 10)
                current = [affected.get(url, url) for url in current]
                # The four admitted website locales now link to the separately
                # published Android Labs channel. Preserve the frozen inactive
                # Chinese draft until its independent admission review; permit
                # exactly this single new public destination and no other link.
                labs = "https://github.com/ocfproject-org/ocf-app-labs/releases"
                self.assertEqual(current.count(labs), 1)
                self.assertNotIn(labs, draft)
                current.remove(labs)
            self.assertEqual(Counter(current), Counter(draft), item)
        registry = read(ROOT / "docs/localization/website-locales.json")
        zh = next(locale for locale in registry["locales"] if locale["tag"] == "zh-Hans")
        self.assertEqual(zh["status"], "planned")
        self.assertEqual(zh["fallback"], "en-US")


if __name__ == "__main__":
    unittest.main()
