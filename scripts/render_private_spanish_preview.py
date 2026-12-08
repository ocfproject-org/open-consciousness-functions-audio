"""Render the pinned Nutricia draft to stdout for a loopback-only site preview.

Not part of build_public_site.py. The Pages publication guard rejects this
route and the page marker independently, even if the file is moved.
"""
import argparse
import hashlib
from html import escape
import json
from pathlib import Path
import re
import sys

ROUTE = "__locale-preview"
PAGE_MARKER = "ocf-private-locale-preview"
SOURCE = "101bb666ca87afffac54ffa39f9b120f2e84e571"
DIGEST = "533f9bef9eaf054b443c2f653e6767df6b923952881f5e81d7e63e02c7a74bae"
_TEMPLATE = {
    "id": "OCF-TPL-SESSION-HPLUS-LOCKED-008",
    "revision": "OCF-SHARED-SESSION-003",
    "version": "8.0.0",
}
_ID = re.compile(r"[a-z0-9][a-z0-9.-]{0,180}")


def _entries(blob, expected_digest):
    if len(blob) > 128 * 1024 or hashlib.sha256(blob).hexdigest() != expected_digest:
        raise ValueError("Spanish preview digest mismatch")
    doc = json.loads(blob)
    required = {
        "schema": "ocf-complete-session-text-preview/v1",
        "status": "provisional",
        "locale": "es",
        "function_id": "OCF-BOD-010",
        "scope": "default-narration-text-only",
        "template": _TEMPLATE,
    }
    if (
        not isinstance(doc, dict)
        or any(doc.get(key) != value for key, value in required.items())
        or doc.get("production_authorized") is not False
        or doc.get("official_audio_available") is not False
    ):
        raise ValueError("Expected the provisional Spanish text-only Nutricia script")
    rows = doc.get("events")
    if not isinstance(rows, list) or len(rows) != 43:
        raise ValueError("Expected all 43 default narration events")
    ids, sources = set(), {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid narration event")
        id_, section, key, words = (row.get(k) for k in ("id", "section", "key", "text"))
        if (
            not all(isinstance(s, str) and _ID.fullmatch(s) for s in (id_, section, key))
            or id_ in ids
            or not isinstance(words, str)
            or not words.strip()
            or "{{" in words
            or "}}" in words
            or sources.setdefault(key, words) != words
        ):
            raise ValueError("Invalid or inconsistent narration event")
        ids.add(id_)
    if rows[0]["id"] != "function-opener.block" or rows[-1]["id"] != "function-closer.block":
        raise ValueError("Unexpected script boundaries")
    return rows


def render(blob, *, expected_digest=DIGEST):
    rows = _entries(blob, expected_digest)
    events = []
    for row in rows:
        paras = "".join(f"<p>{escape(para)}</p>" for para in row["text"].split("\n\n"))
        events.append(f'<div class="event" id="{escape(row["id"])}">{paras}</div>')
    body = "\n".join(events)
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="{PAGE_MARKER}" content="draft">
<title>Nutricia: guion en español (borrador) | OCF</title>
<style>
:root {{ color-scheme: light dark }}
body {{ font: 1.0625rem/1.6 system-ui; margin: auto; max-width: 44rem; padding: 1rem;
        overflow-wrap: anywhere; }}
header {{ border-block-end: 1px solid; margin-block-end: 2rem; }}
h1, h2 {{ line-height: 1.25; }}
.event {{ border-block-end: 1px solid; padding-block: .5rem; }}
a:focus-visible {{ outline: 2px solid; outline-offset: .2rem; }}
</style>
</head>
<body>
<header><p>OCF · Vista previa privada</p>
<h1>Nutricia: guion en español</h1>
<p><strong>Borrador.</strong> Guion completo de la sesión predeterminada, con regreso
al estado de vigilia. Esta página no incluye audio en español ni las etapas opcionales.</p>
<p><a href="/functions/OCF-BOD-010/" hreflang="en-US">Ver la guía original en inglés</a></p></header>
<main><h2>Guion de la sesión</h2>
{body}
</main>
<footer><p><a href="https://github.com/ocfproject-org/open-consciousness-functions/commit/{SOURCE}"
hreflang="en-US">Fuente de este borrador</a></p></footer>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    args = parser.parse_args()
    with args.script.open("rb") as script:
        sys.stdout.write(render(script.read(128 * 1024 + 1)))


if __name__ == "__main__":
    main()
