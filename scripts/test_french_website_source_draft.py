"""Check source-only French drafts without enabling any public routes."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import unittest

from build_public_site import _feedback_contact
from preview_es_learn import DATA, load_projection
from rehearse_fr_site import parse, translate_dom

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "docs/localization/drafts/fr"
UI = DRAFT / "staging-ui"


def read(p):
    return json.loads(p.read_bytes())


class FrenchSourceDraftTest(unittest.TestCase):
    def test_feedback_mailbox_is_not_translated(self):
        doc = parse("<html><main>" + _feedback_contact() + "<p>feedback</p></main></html>")
        pairs = {source: localized for source, localized in
                 read(DRAFT / "contribution-messages.json")["messages"].values()}
        pairs["feedback"] = "commentaires"
        translate_dom(doc, pairs, Counter())
        address, = doc.xpath('//*[@class="feedback-address"]')
        self.assertEqual(" ".join(address.text_content().split()),
                         "feedback [at] ocfproject [dot] org")
        self.assertEqual(address.xpath("./span/@aria-label"), ["arobase", "point"])
        self.assertEqual(doc.xpath("//main/p/text()"), ["commentaires"])
        self.assertEqual(doc.xpath('//section[@id="feedback"]/h2/text()'),
                         ["Partager vos commentaires"])

    def test_full_learn_projection(self):
        _, coverage, _, _, render = load_projection(DATA, DRAFT, locale="fr")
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
            self.assertTrue(all(len(row) == 2 and row[1].strip() for row in rows), name)
            source = "\n".join(row[0] for row in rows) + "\n"
            self.assertEqual(hashlib.sha256(source.encode()).hexdigest(),
                             record["sourceColumnSha256"], name)
        editorial = read(UI / "fr-editorial-residue-source.json")["entries"]
        self.assertEqual(len(editorial), 23)
        for key, row in editorial.items():
            self.assertEqual(hashlib.sha256(row["source"].encode()).hexdigest()[:12], key)
            self.assertTrue(row["translation"].strip())
        smart = read(UI / "fr-smart-play-ui.json")
        self.assertEqual(list(smart), receipt["smartPlayKeys"])
        trans = read(UI / "fr-transcript-ui.json")
        self.assertEqual(list(trans["sections"]), receipt["transcriptSections"])
        for k, v in receipt["technicalCategories"].items():
            self.assertEqual(list(read(UI / "fr-guide-technical.json")[k]), v)
        affirm = read(UI / "fr-affirmation-display.json")["fr"]
        self.assertEqual(list(affirm["messages"]), receipt["affirmationMessageKeys"])
        self.assertEqual(list(affirm["categories"]), receipt["affirmationCategoryIds"])
        tokens = lambda text: re.findall(r"\$\{[^}]+\}", text)
        for source, translated in affirm["messages"].items():
            self.assertEqual(tokens(source), tokens(translated), source)
        self.assertTrue(all(s.strip() for s in smart.values()))

    def test_original_affirmation_and_historical_cue_identity(self):
        root = ROOT / "docs/localization"
        relative = "site/assets/js/affirmations-data.js"
        # The receipt pins the Git blob, not platform-dependent CRLF checkout bytes.
        source = subprocess.check_output(["git", "show", "HEAD:" + relative], cwd=ROOT)
        checked_out = (ROOT / relative).read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(checked_out, source)
        blob = hashlib.sha1(b"blob " + str(len(source)).encode() + b"\0" + source).hexdigest()
        fr = read(root / "affirmations-drafts/fr.json")
        self.assertEqual(fr["status"], "draft-not-enabled")
        self.assertEqual(fr["sourceGitBlob"], blob)
        self.assertEqual(len(fr["entries"]), 783)
        self.assertTrue(all(value.strip() for value in fr["entries"].values()))
        for locale in ("es", "pt-BR"):
            prior = read(root / f"affirmations-drafts/{locale}.json")
            self.assertEqual(prior["sourceGitBlob"], blob)
            self.assertEqual(set(prior["entries"]), set(fr["entries"]))
        old = read(root / "historical-human-plus-cues.json")
        new = read(DRAFT / "historical-morning-cues-candidate.json")
        self.assertEqual(set(old["rows"]), set(new["rows"]))
        self.assertEqual(len(new["rows"]), 65)
        self.assertEqual({k: v for k, v in new["conventions"].items() if k != "fr"},
                         old["conventions"])
        for ident, row in new["rows"].items():
            self.assertEqual({k: v for k, v in row.items() if k != "fr"}, old["rows"][ident])
            self.assertTrue(row["fr"]["cue"].startswith("Active : "))
        self.assertEqual({k: v for k, v in new.items() if k not in ("rows", "conventions")},
                         {k: v for k, v in old.items() if k not in ("rows", "conventions")})
