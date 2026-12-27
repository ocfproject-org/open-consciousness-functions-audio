"""Private, independent Audio text-component receipt producer.

No publisher descriptor, media authority, timing, deployment or endpoint.
Source and English pins must be supplied independently by the reviewer.
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

from historical_morning_translations import read_pack

LOCALES = ("en-US", "es", "pt-BR")
PATHS = (
    "site/assets/js/affirmations-data.js",
    "docs/localization/affirmations-drafts/es.json",
    "docs/localization/affirmations-drafts/pt-BR.json",
    "scripts/morning_originals.json",
    "docs/localization/historical-human-plus-cues.json",
)
COMMIT = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"[0-9a-f]{64}")
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,255}")
LIMIT = 16 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compact(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def strict_json(raw):
    def object_pairs(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON member")
            result[key] = value
        return result

    return json.loads(raw, object_pairs_hook=object_pairs)


def stable_ids(rows):
    keys = [row["id"] for row in rows]
    require(bool(keys) and len(keys) == len(set(keys))
            and all(isinstance(key, str) and ID.fullmatch(key) for key in keys),
            "invalid or duplicate stable ID")
    return sorted(keys)


def extract_english(source):
    # Execute only the independently verified first-party data source.
    # No require(), filesystem, process or network API is provided in the VM.
    command = """
const fs = require('node:fs');
const vm = require('node:vm');
const moduleData = {exports: {}};
vm.runInNewContext(fs.readFileSync(0, 'utf8'), {module: moduleData}, {timeout: 3000});
process.stdout.write(JSON.stringify(moduleData.exports));
"""
    output = subprocess.run(["node", "-e", command], input=source,
                            capture_output=True, check=True, timeout=15).stdout
    require(0 < len(output) <= LIMIT, "invalid English data export")
    return strict_json(output)


def project_affirmations(english, draft, locale, english_blob):
    require(set(english) == {"categories", "lines"}, "English affirmation schema")
    require(isinstance(english["categories"], dict) and bool(english["categories"]),
            "missing categories")
    categories = list(english["categories"])
    require(all(isinstance(key, str) and ID.fullmatch(key) for key in categories),
            "invalid category ID")
    require(isinstance(english["lines"], list), "affirmation rows")
    identities = stable_ids(english["lines"])
    if locale != "en-US":
        require(set(draft) == {"schema", "locale", "status", "sourceRevision", "sourceGitBlob", "entries"}
                and type(draft["schema"]) is int and draft["schema"] == 1
                and draft["locale"] == locale and draft["status"] == "draft-not-enabled"
                and isinstance(draft["sourceRevision"], str) and COMMIT.fullmatch(draft["sourceRevision"])
                and draft["sourceGitBlob"] == english_blob
                and isinstance(draft["entries"], dict) and set(draft["entries"]) == set(identities),
                "localized affirmation source or identity mismatch")
    rows = []
    for row in english["lines"]:
        require(set(row) in ({"id", "category", "text"}, {"id", "category", "text", "archived"})
                and row["category"] in categories
                and ("archived" not in row or row["archived"] is True)
                and isinstance(row["text"], str) and row["text"].strip(),
                "invalid canonical affirmation row")
        text = row["text"] if locale == "en-US" else draft["entries"][row["id"]]
        require(isinstance(text, str) and bool(text.strip()), "invalid localized affirmation")
        rows.append({**row, "text": text})
    return {"schema": 1, "locale": locale, "status": "canonical" if locale == "en-US"
            else "draft-not-enabled", "categoryIds": categories, "lines": rows}


def project_historical(raw_source, translations, locale):
    # Reuse the source's established exact-ID and numerical/prefix validator.
    # Isolate the immutable source bytes rather than re-reading working paths.
    source = strict_json(raw_source)
    strict_json(translations)
    with tempfile.TemporaryDirectory(prefix="ocf-historical-review-") as directory:
        original = Path(directory) / "original.json"
        draft = Path(directory) / "draft.json"
        original.write_bytes(raw_source)
        draft.write_bytes(translations)
        pack, originals = read_pack(original, draft)
    rows = []
    for row in source["rows"]:
        require(row["id"] in originals, "historical original mismatch")
        display = ({"title": row["title"], "cue": row["text"]} if locale == "en-US"
                   else pack["rows"][row["id"]][locale])
        rows.append({"id": row["id"], "original": row, "display": display})
    stable_ids(rows)
    return {"schema": 1, "locale": locale,
            "status": "canonical-original" if locale == "en-US" else pack["status"],
            "originalSourceCommit": source["source_commit"], "sources": source["sources"],
            "convention": None if locale == "en-US" else pack["conventions"][locale],
            "rows": rows}


def review(root, core_revision, audio_revision, sequence, pins):
    root = Path(root).resolve()
    require(type(sequence) is int and 1 <= sequence <= 9_999_999_999,
            "invalid generation sequence")
    require(isinstance(core_revision, str) and COMMIT.fullmatch(core_revision)
            and isinstance(audio_revision, str) and COMMIT.fullmatch(audio_revision),
            "invalid revision")
    require(set(pins) == {"schema", "audioRevision", "sourceSha256", "sourceGitBlobs", "englishSha256"}
            and type(pins["schema"]) is int and pins["schema"] == 1
            and pins["audioRevision"] == audio_revision
            and set(pins["sourceSha256"]) == set(PATHS)
            and set(pins["sourceGitBlobs"]) == set(PATHS)
            and set(pins["englishSha256"]) == {"affirmations", "historical"},
            "independent source and English pins required")

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, timeout=30)

    require(Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve() == root
            and git("rev-parse", "HEAD").decode().strip() == audio_revision
            and not git("status", "--porcelain", "--untracked-files=all").strip(),
            "select an exact clean Audio checkout")
    sources = {}
    for path in PATHS:
        raw = git("show", f"{audio_revision}:{path}")
        require(0 < len(raw) <= LIMIT and pins["sourceSha256"][path] == sha(raw)
                and pins["sourceGitBlobs"][path] == git_blob(raw), "source pin mismatch: " + path)
        sources[path] = raw
    english = extract_english(sources[PATHS[0]])
    receipts, components = {}, {}
    for locale in LOCALES:
        draft = None if locale == "en-US" else strict_json(sources[PATHS[1 if locale == "es" else 2]])
        projected = {
            "affirmations": (project_affirmations(english, draft, locale,
                                                  pins["sourceGitBlobs"][PATHS[0]]), "lines", "affirmation"),
            "historical": (project_historical(sources[PATHS[3]], sources[PATHS[4]], locale),
                           "rows", "historical"),
        }
        receipts[locale], components[locale] = {}, {}
        for kind, (document, field, identity) in projected.items():
            raw = compact(document)
            require(0 < len(raw) <= LIMIT, "component limit exceeded")
            digest = sha(raw)
            if locale == "en-US":
                require(isinstance(pins["englishSha256"][kind], str)
                        and DIGEST.fullmatch(pins["englishSha256"][kind])
                        and pins["englishSha256"][kind] == digest, "English pin differs: " + kind)
            receipts[locale][kind] = {
                "kind": kind, "locale": locale, "sequence": sequence,
                "coreRevision": core_revision, "audioRevision": audio_revision,
                "sha256": digest, "bytes": len(raw), "identities": {identity: stable_ids(document[field])},
            }
            components[locale][kind] = base64.b64encode(raw).decode("ascii")
    return {"schema": "ocf-audio-source-review/v1", "sequence": sequence,
            "coreRevision": core_revision, "audioRevision": audio_revision,
            "audioReceipts": receipts, "audioBytesBase64": components,
            "productionAuthorized": False, "recordingReceiptVerified": False,
            "publicationDescriptorAdmitted": False, "authoredTimingVerified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--core-revision", required=True)
    parser.add_argument("--audio-revision", required=True)
    parser.add_argument("--sequence", required=True, type=int)
    parser.add_argument("--pins", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = review(args.root, args.core_revision, args.audio_revision, args.sequence,
                    strict_json(args.pins.read_bytes()))
    # Never overwrite a previously produced review, and do not expose partial output.
    with tempfile.TemporaryDirectory(prefix=".audio-source-review-", dir=args.output.parent) as directory:
        staged = Path(directory) / "review.json"
        staged.write_bytes(compact(result))
        args.output.hardlink_to(staged)


if __name__ == "__main__":
    main()
