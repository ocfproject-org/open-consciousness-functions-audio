"""Compile only the upstream stereo component and its existing client behavior."""
import hashlib
import json

from build_public_site import _stereo_test
from knowledge_base import h


ROUTE = "listening/stereo-check"
START = "  // Local, short stereo signal only: no recording, remote request or device detection."
MARKUP_SHA = "0aacd36183c5bd5e548507bd454436d3a3572426c869627b799fd707dd213f09"
CLIENT_SHA = "e8183af14e04cf6bd9583bfc86722e05cf0a061f6e14e82e31da21fbda9ccc68"
END = "  const legacyParams = new URLSearchParams(location.search);"
HIDE_FALLBACK = "  document.querySelectorAll('[data-no-script-note]').forEach(note => { note.hidden = true; });"
DIRECTION_SOURCE = "`Playing ${channel === 0 ? 'left' : 'right'} channel only.`"


def compile_stereo(root, drafts):
    from preview_es_learn import read, require

    cases = read(drafts / "stereo-check-messages.json")["messages"]
    markup = _stereo_test()
    require(hashlib.sha256(markup.encode("utf-8")).hexdigest() == MARKUP_SHA,
            "English stereo markup changed; reconcile private bindings")
    for key, (source, translated) in cases.items():
        require(markup.count(h(source)) == 1,
                f"English stereo markup binding changed: {key}")
        markup = markup.replace(h(source), h(translated), 1)

    raw_script = (root / "site/assets/js/docs.js").read_text(encoding="utf-8")
    require(raw_script.count(START) == raw_script.count(END) == raw_script.count(HIDE_FALLBACK) == 1,
            "English stereo client module boundaries changed")
    start = raw_script.index(START)
    end = raw_script.index(END, start)
    script = raw_script[start:end]
    require(hashlib.sha256(script.encode("utf-8")).hexdigest() == CLIENT_SHA,
            "English stereo client behavior changed; reconcile private bindings")
    source_messages = read(drafts / "playback-catalog-messages.json")
    runtime = {key.removeprefix("docs.stereo."): pair for key, pair in
               source_messages["sources"]["site/assets/js/docs.js"]["messages"].items()
               if key.startswith("docs.stereo.")}
    require(set(runtime) == {"stopped", "unsupported", "preparing", "both-played",
                             "finished", "left-only", "right-only", "failed"},
            "Spanish stereo runtime message coverage changed")
    quote = lambda value: json.dumps(value, ensure_ascii=False)
    for key, (source, translated) in runtime.items():
        if key in {"left-only", "right-only"}:
            expected = f"Playing {key.split('-')[0]} channel only."
            require(source == expected, f"English stereo channel message changed: {key}")
            continue
        literal = "'" + source + "'"
        require(script.count(literal) == 1, f"English stereo client message changed: {key}")
        script = script.replace(literal, quote(translated), 1)
    require(script.count(DIRECTION_SOURCE) == 1, "English stereo channel expression changed")
    left, right = (quote(runtime[key][1]) for key in ("left-only", "right-only"))
    script = script.replace(DIRECTION_SOURCE, f"(channel === 0 ? {left} : {right})", 1)
    return cases["stereo.title"][1], markup, "(() => {\n  'use strict';\n" + HIDE_FALLBACK + "\n" + script + "})();\n"
