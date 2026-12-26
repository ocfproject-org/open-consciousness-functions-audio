"""Project the verified Simplified Chinese app text into a separate guide-only web rehearsal.

Never publish the app pack or label provisional untimed reading text as a
recorded Simplified Chinese transcript. The original audio and time-aligned English
transcript links remain exactly as they were.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import os
import subprocess
from tempfile import TemporaryDirectory

from lxml import etree, html

ROOT = Path(__file__).resolve().parents[1]
COPY = ROOT / "docs/localization/drafts/zh-Hans/staging-ui/zh-Hans-transcript-ui.json"
CORE = os.environ["ZH_CORE_REVISION"]
PERSONAL = os.environ["ZH_PERSONAL_SHA256"]
PREPARATION = os.environ["ZH_PREP_SHA256"]
SOURCE_REPO = "https://github.com/ocfproject-org/open-consciousness-functions/blob/"
ANCHOR = "guion-zh-hans"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def exact(path, expected):
    raw = path.read_bytes()
    require(sha(raw) == expected, "Simplified Chinese projection source hash mismatch")
    return json.loads(raw)


def render(input_root, core, personal, preparation, output, projector, projector_python, prefix="/zh-hans/"):
    require(not output.exists() and not output.is_relative_to(ROOT),
            "Use a new private rehearsal directory outside the checkout")
    require(prefix.startswith("/") and prefix.endswith("/"), "Invalid locale route prefix")
    pack = exact(personal, PERSONAL)
    prep = exact(preparation, PREPARATION)
    copy = json.loads(COPY.read_bytes())
    require(pack["schema"] == "ocf-app-personal-script-draft/v1"
            and pack["core_revision"] == CORE and pack["locale"] == "zh-Hans"
            and pack["status"] == "provisional"
            and not pack["production_authorized"] and not pack["official_audio_available"],
            "Not the reviewed Simplified Chinese text-only pack")
    require(prep["locale"] == "zh-Hans" and prep["source_commit"] == CORE
            and prep["status"] == "provisional" and prep["recording_id"] == "preparation-learning",
            "Preparation source identity mismatch")
    records = {r["id"]: r for r in pack["functions"]}
    paths = {p.parent.name: p for p in input_root.glob("functions/OCF-*/index.html")}
    sources = {p.name.split("-")[0] + "-" + p.name.split("-")[1] + "-" + p.name.split("-")[2]: p
               for p in (core / "locales/zh-Hans").glob("OCF-*.yaml")}
    require(len(pack["functions"]) == len(records) == 59
            and records.keys() == paths.keys() == sources.keys(), "Guide/text/source ID mismatch")
    output.mkdir()
    dest_text = output / "transcriptions"
    dest_text.mkdir()
    keys = set()
    occurrences = 0
    file_receipts = {}
    for fid, row in records.items():
        require(re.fullmatch(r"OCF-[A-Z]+-\d{3}", fid)
                and row["status"] == "ready-for-text-preview", "Unadmitted guide text")
        original = paths[fid].read_bytes()
        doc = html.document_fromstring(original, parser=html.HTMLParser(encoding="utf-8"))
        require(doc.get("lang") == "zh-Hans" and not doc.xpath(f"//*[@id='{ANCHOR}']"),
                "Guide projection is not a fresh Simplified Chinese rehearsal")
        main = doc.xpath("//main/article | //main//article[contains(concat(' ',normalize-space(@class),' '),' docs-content ')]")
        require(len(main) == 1, "Guide content container changed")
        before = doc.xpath("//audio/@data-format-sources | //audio/@data-session-locale | //*[@data-transcript-src]/@data-transcript-src")
        box = etree.Element("section", {"class": "guide-section", "id": ANCHOR,
                                       "aria-labelledby": ANCHOR + "-title"})
        main[0].append(box)
        etree.SubElement(box, "h2", id=ANCHOR + "-title").text = copy["heading"]
        etree.SubElement(box, "p").text = copy["intro"] + " " + copy["audio"]
        filename = f"{fid}-zh-Hans.txt"
        downloads = etree.SubElement(box, "p")
        etree.SubElement(downloads, "a", href=prefix + "transcriptions/" + filename,
                         download=filename).text = copy["download"]
        source = SOURCE_REPO + CORE + "/" + sources[fid].relative_to(core).as_posix()
        link = etree.SubElement(downloads, "a", href=source, attrib={"class": "transcript-source"})
        link.text = copy["source"]
        link.tail = " "
        details = etree.SubElement(box, "details", attrib={"class": "localized-session-transcript"})
        etree.SubElement(details, "summary").text = copy["read"]
        lines = [row["title"], copy["heading"], "", copy["intro"], copy["audio"]]
        rendered = []
        for section, group in itertools.groupby(row["events"], key=lambda event: event["section"]):
            heading = copy["sections"][section]
            etree.SubElement(details, "h3").text = heading
            lines.extend(("", heading, ""))
            for event in group:
                text = event["text"]
                require(event["locale"] == "zh-Hans" and sha(text.encode()) == event["revision"]
                        and "{{" not in text and "}}" not in text, "Unresolved or altered script event")
                require(event["key"] not in {"hplus.optional.affirmation.gateway",
                                              "hplus.optional.affirmation.synccreation"},
                        "Held text must not be rendered")
                etree.SubElement(details, "p", attrib={"data-prompt-key": event["key"]}).text = text
                lines.extend((text, ""))
                rendered.append(text)
                keys.add(event["key"])
                occurrences += 1
        require(rendered == [e["text"] for e in row["events"]], "Script ordering changed")
        body = ("\n".join(lines).rstrip()+"\n").encode()
        (dest_text / filename).write_bytes(body)
        file_receipts[filename] = sha(body)
        require(doc.xpath("//audio/@data-format-sources | //audio/@data-session-locale | //*[@data-transcript-src]/@data-transcript-src") == before,
                "Original audio/transcript identity changed")
        dest = output / "functions" / fid / "index.html"
        dest.parent.mkdir(parents=True)
        dest.write_bytes(html.tostring(doc, encoding="utf-8", doctype="<!doctype html>")+b"\n")
        require(paths[fid].read_bytes() == original, "Input guide was modified")
    require(len(keys) == 235 and occurrences == 2556, "Simplified Chinese event coverage mismatch")
    # A narration event can itself contain multiple paragraphs. Re-run the
    # exact Core-backed projector (which validates 52 ordered events and all
    # symbolic cue bindings), then compare its bytes rather than counting
    # paragraphs as if each paragraph were a timed event.
    with TemporaryDirectory(prefix="ocf-fr-preparation-") as scratch:
        target = Path(scratch) / "projection"
        subprocess.run([str(projector_python), str(projector), "--write", "--output-dir", str(target)],
                       check=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1",
                                        "PYTHONPATH": str(core / "scripts")})
        require((target / "zh-Hans.json").read_bytes() == preparation.read_bytes(),
                "Simplified Chinese Preparation is not the exact independent projection")
    text = prep["transcript"]
    require(text.strip() and "{{" not in text and "}}" not in text,
            "Simplified Chinese standalone Preparation contains unresolved text")
    body = (prep["title"] + "\n" + copy["heading"] + "\n\n" + copy["intro"] + " "
            + copy["audio"] + "\n\n" + text.strip() + "\n").encode()
    filename = "preparation-learning-zh-Hans.txt"
    (dest_text / filename).write_bytes(body)
    file_receipts[filename] = sha(body)
    receipt = {"scope": "private guide-only rehearsal with untimed Simplified Chinese reading text",
               "core_revision": CORE, "guide_count": 59, "prompt_keys": len(keys),
               "event_occurrences": occurrences, "preparation_events": 52, "text_files": file_receipts}
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print("59 Simplified Chinese guide scripts, 2,556 ordered prompts, 235 keys, and 52 Preparation events")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("input_root", "core", "personal", "preparation", "output"):
        p.add_argument(name, type=Path)
    p.add_argument("--projector", required=True, type=Path)
    p.add_argument("--projector-python", required=True, type=Path)
    p.add_argument("--prefix", default="/zh-hans/")
    a = p.parse_args()
    render(a.input_root.resolve(), a.core.resolve(), a.personal.resolve(), a.preparation.resolve(),
           a.output.resolve(), a.projector.resolve(), a.projector_python.absolute(), a.prefix)
