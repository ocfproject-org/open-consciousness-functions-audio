"""Independently verify a private exact five-language candidate; publish nothing."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit, unquote
from lxml import html

from preparation_sections_admission import inventory, fingerprint
from rehearse_zh_hans_routing import BASES, TAG, old_route, parse, targets, verify, config


def digest(raw):
    return sha256(raw).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_candidate(plan, baseline, proof, candidate):
    require(plan["enabled"] is False, "Rehearsal cannot itself deploy")
    base, spec = plan["baseline"], plan["candidate"]
    original = inventory(baseline)
    proof_raw = proof.read_bytes()
    require(len(original) == base["files"] and fingerprint(original) == base["tree_sha256"]
            and digest(proof_raw) == base["proof_sha256"]
            and json.loads(proof_raw)["candidate_tree_sha256"] == base["tree_sha256"],
            "Wrong independently verified French / four-language rollback artifact")
    actual = inventory(candidate)
    require(original.keys() <= actual.keys(), "Existing source files removed")
    paths = [p.relative_to(baseline) for p in sorted(baseline.rglob("index.html"))
             if p.relative_to(baseline).parts[0] not in {"es", "pt-br", "fr", "experiments"}]
    require(len(paths) == spec["zh_hans_routes"]
            and {p.as_posix() for p in paths} == {p.relative_to(candidate / "zh-hans").as_posix()
                                                 for p in (candidate / "zh-hans").rglob("index.html")},
            "Localized route inventory changed")
    controls = {}
    guide_count = audio_cards = prompt_count = 0
    keys = set()
    all_docs = {}

    def document(path):
        if path not in all_docs:
            all_docs[path] = html.parse(str(path), parser=html.HTMLParser(encoding="utf-8"))
        return all_docs[path]

    local_targets = local_anchors = 0
    for p in paths:
        suffix = p.as_posix().removesuffix("index.html")
        for tag, prefix in BASES.items():
            name = (Path(prefix) / p).as_posix()
            expected, _ = old_route((baseline / name).read_bytes(), tag, suffix)
            require((candidate / name).read_bytes() == expected, "Unapproved existing route delta: " + name)
            controls[name] = digest(expected)
        localized = candidate / "zh-hans" / p
        page = parse(localized.read_bytes())
        verify(page, TAG, {**targets(suffix), TAG: "/zh-hans/" + suffix})
        require(page.get("lang") == TAG, "Wrong page language")
        if suffix == "preparation-learning/":
            require(config(page)["sections"]["preparation.transcript"]["anchors"][TAG] == "guion-zh-hans",
                    "Preparation route map mismatch")
        d = document(localized)
        if p.parts[0] == "functions" and len(p.parts) == 3:
            en = document(baseline / p)
            q = "//audio/@data-session-locale | //audio/@data-format-sources | //source/@src"
            require(en.xpath(q) == d.xpath(q) and set(d.xpath("//audio/@data-session-locale")) == {"en-US"},
                    "Original audio identity changed")
            for q in ("//track/@src", "//*[@data-transcript-src]/@data-transcript-src"):
                require([urljoin("/" + p.as_posix(), x) for x in en.xpath(q)] ==
                        [urljoin("/zh-hans/" + p.as_posix(), x) for x in d.xpath(q)],
                        "Original timed-text path changed")
            texts = d.xpath('//*[@id="guion-zh-hans"]//*[@data-prompt-key]')
            require(texts and all(re.search(r"[\u4e00-\u9fff]", t.text_content()) and
                                  "{{" not in t.text_content() for t in texts), "Incomplete localized reading")
            keys.update(t.get("data-prompt-key") for t in texts)
            prompt_count += len(texts)
            guide_count += 1
            audio_cards += len(d.xpath("//audio[@data-session-locale]"))
            links = d.xpath('//*[@id="guion-zh-hans"]//a[contains(@class,"transcript-source")]/@href')
            require(len(links) == 1 and ("/" + plan["source"]["core_revision"] + "/") in links[0],
                    "Wrong published Core source link")
        for anchor in d.xpath("//a[@href]"):
            target = urlsplit(urljoin("/zh-hans/" + p.as_posix(), anchor.get("href")))
            if target.scheme or target.netloc:
                continue
            path = candidate / unquote(target.path).lstrip("/")
            if path.is_dir():
                path /= "index.html"
            require(path.is_file(), "Missing local link: " + str(p) + " / " + anchor.get("href"))
            local_targets += 1
            if target.fragment and path.suffix == ".html":
                require(document(path).xpath('//*[@id=$i or @name=$i]', i=unquote(target.fragment)),
                        "Missing local anchor: " + str(p) + " / " + anchor.get("href"))
                local_anchors += 1
    require((guide_count, audio_cards, prompt_count, len(keys)) == (59, 175, 2556, 235),
            "Guide, recording or ordered reading coverage changed")
    learn = {"learn/faq": 118, "learn/glossary": 154, "learn/sources": 130, "learn/history/miranon": 50}
    for route, count in learn.items():
        entries = document(candidate / "zh-hans" / route / "index.html").xpath("//*[@data-learn-entry]")
        require(len(entries) == count, "Learn entry count changed")
        require(all(re.search(r"[\u4e00-\u9fff]", e.xpath("./summary/small")[0].text or "") for e in entries),
                "Untranslated Learn category")
    require(len(controls) == spec["existing_route_controls"], "Existing route scope changed")
    changed = {name for name in original if original[name] != actual[name]}
    require(changed == set(controls), "Existing language/site file changed outside strict route controls")
    added = actual.keys() - original.keys()
    zh = {name for name in added if name.startswith("zh-hans/")}
    require(len(zh) == spec["zh_hans_files"] and
            added - zh == {"staging-language-zh-hans.js", "preparation-section-language-zh-hans.js"},
            "Unexpected localized files or runtime additions")
    require(not any(re.search(r"\.(mp3|flac|wav|ogg|m4a|mp4|webm)$", k, re.I) for k in added | changed),
            "Unexpected media changes")
    require(len(actual) == spec["files"] and fingerprint(actual) == spec["tree_sha256"],
            "Candidate differs from pinned full tree")
    require(inventory(baseline) == original, "Original rollback source mutated")
    return {
        "scope": "non-deploying Simplified Chinese exact-tree rehearsal", "production_authorized": False,
        "baseline_tree_sha256": base["tree_sha256"], "candidate_tree_sha256": spec["tree_sha256"],
        "existing_route_controls": len(controls), "unchanged_existing_files": len(original) - len(controls),
        "zh_hans_files": len(zh), "total_files": len(actual),
        "guides": guide_count, "recording_cards": audio_cards, "ordered_prompt_events": prompt_count,
        "prompt_keys": len(keys), "learn_records": sum(learn.values()),
        "local_links": local_targets, "local_anchors": local_anchors,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "baseline", "proof", "candidate"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    result = verify_candidate(json.loads(a.plan.read_bytes()), a.baseline.resolve(),
                              a.proof.resolve(), a.candidate.resolve())
    print(json.dumps(result, sort_keys=True))
