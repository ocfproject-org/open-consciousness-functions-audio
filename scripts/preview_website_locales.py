"""Assemble the two pinned private website previews without invoking the production exporter."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import yaml

CORE = "cd221c5d39d21a071419607753f546948287b13e"
PACKS = {
    "es": ("ec2e3022193e488bfdb53a1be9364dd86be3e13b", "_preview-es-learn", "preview_es_learn.py",
           "Guías de funciones", "Vista previa privada • Borrador", "Afirmaciones", "Mi mañana", "Guías",
           ("--include-onboarding", "--include-stereo-check", "--include-theme-preferences",
            "--include-listening-guide", "--include-contribution-guide", "--include-android-privacy-guide")),
    "pt-BR": ("3a2951a282f305903ff48ffcb2b4a6a7cda74f70", "_preview-pt-br-install", "preview_pt_br_install.py",
              "Guias de funções", "Prévia privada • Rascunho", "Afirmações", "Minha manhã", "Guias",
              ("--include-learn", "--include-theme-preferences", "--include-listening-guide",
               "--include-contribution-guide")),
}
ID = re.compile(r"OCF-[A-Z]+-[0-9]{3}")
COMMAND_ID = re.compile(r"OCF-CMD-[A-Z0-9-]+")
H = html.escape


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, *args])


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def verify_head(repo, expected):
    # Do not execute helper scripts from mutable working copies or unknown commits.
    require(git(repo, "rev-parse", "HEAD").decode().strip() == expected, "Unexpected Core commit")


def collect(repo, locale, canonical=None):
    rows = {}
    for path in git(repo, "ls-tree", "-r", "--name-only", CORE, "--", f"locales/{locale}/").decode().splitlines():
        if not re.fullmatch(r"OCF-[A-Z]+-[0-9]{3}-.+\.yaml", Path(path).name):
            continue
        raw = git(repo, "show", f"{CORE}:{path}")
        item = yaml.safe_load(raw)
        fid = item["function_id"]
        require(item["locale"] == locale and ID.fullmatch(fid) and fid not in rows, f"Invalid guide identity: {path}")
        rows[fid] = item, hashlib.sha256(raw).hexdigest()
    if canonical is None:
        require(len(rows) == 59, "Unexpected canonical guide coverage")
    else:
        require(rows.keys() == canonical.keys(), f"{locale}: guide IDs diverge from English")
    return rows


def entry(value):
    result = value["text"]
    require(isinstance(result, str) and result.strip(), "Missing guide text")
    return H(result)


def page(locale, title, body):
    return (f'<!doctype html><html lang="{locale}"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="robots" content="noindex,nofollow,noarchive">'
            f'<title>{title}</title></head><body><main>{body}</main></body></html>\n')


def write(folder, text):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(text, encoding="utf-8")


def render_guides(target, locale, rows, canonical):
    _, _, _, label, disclaimer, affirmations, morning, guide, _ = PACKS[locale]
    links = []
    for fid, (item, _) in sorted(rows.items()):
        title = entry(item["title"])
        commands = [item["activation"], *(item.get("secondary_commands") or ())]
        original = canonical[fid][0]
        exact_ids = {cmd["command_id"] for cmd in [original["activation"], *(original.get("secondary_commands") or ())]}
        ids = [cmd["command_id"] for cmd in commands]
        require(len(ids) == len(set(ids)) and set(ids) == exact_ids and all(COMMAND_ID.fullmatch(x) for x in ids),
                f"{locale}:{fid}: command identities diverge from English")
        sections = []
        for command in commands:
            # A historical label is not necessarily a documented spoken cue.
            if command.get("control", {}).get("phrase_ref", {}).get("source") == "legacy-command":
                continue
            display = entry(command["display_cue"])
            spoken = entry(command["spoken_cue"])
            steps = "".join(f'<li>{entry(step["instruction"])}</li>' for step in command.get("procedure_steps") or ())
            notes = "".join(f'<p>{entry(command[key])}</p>' for key in ("explanation", "usage") if command.get(key))
            sections.append(f'<section id="{command["command_id"]}"><h2>{display}</h2><p>{spoken}</p>'
                            f'{notes}' + (f'<ol>{steps}</ol>' if steps else "") + '</section>')
        write(target / "functions" / fid, page(locale, title, f'<p>{disclaimer}</p><a href="../">{guide}</a>'
              f'<h1>{title}</h1><p>{entry(item["description"])}</p>' + "".join(sections)))
        links.append(f'<li><a href="{fid}/">{title}</a></li>')
    write(target / "functions", page(locale, label, f'<p>{disclaimer}</p><h1>{label}</h1>'
          f'<nav><a href="../affirmations/">{affirmations}</a> · <a href="../my-morning/">{morning}</a></nav>'
          f'<ul>{"".join(links)}</ul>'))


def ensure_noindex(target):
    marker = '<meta name="robots" content="noindex,nofollow,noarchive">'
    for path in target.rglob("*.html"):
        document = path.read_text(encoding="utf-8")
        if re.search(r'<meta name="robots" content="[^"]*\bnoindex\b', document):
            continue
        require(document.count("</head>") == 1, f"Unexpected preview page structure: {path.relative_to(target)}")
        path.write_text(document.replace("</head>", marker + "</head>"), encoding="utf-8")


def build(audio, core, english, output):
    output = output.resolve()
    english = english.resolve()
    require(not output.exists() and not output.is_relative_to(english) and not output.is_relative_to(audio.resolve())
            and not output.is_relative_to(core.resolve()), "Output must be a new directory outside all sources")
    verify_head(core, CORE)
    canonical = collect(core, "en-US")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".ocf-preview-", dir=output.parent) as folder:
        scratch = Path(folder)
        stage = scratch / "paired"
        stage.mkdir()
        receipts = {}
        for locale, (pin, prefix, script, _, _, _, _, _, flags) in PACKS.items():
            rows = collect(core, locale, canonical)
            checkout = scratch / (locale + "-src")
            checkout.mkdir()
            # Restrict the archive to the pinned PR’s required public-source inputs.
            archive = git(audio, "archive", pin, "docs", "scripts", "site")
            subprocess.run(["tar", "-xf", "-", "-C", checkout], input=archive, check=True)
            isolated = scratch / (locale + "-site")
            subprocess.run([sys.executable, script, "--output", isolated, "--include-affirmations-from", english, *flags],
                           cwd=checkout / "scripts", check=True, stdout=subprocess.PIPE)
            target = stage / prefix
            (isolated / prefix).rename(target)
            render_guides(target, locale, rows, canonical)
            ensure_noindex(target)
            receipts[locale] = {"component": pin, "guides": {fid: digest for fid, (_, digest) in sorted(rows.items())}}
        links = " · ".join(f'<a href="/{pack[1]}/functions/" lang="{locale}">{pack[3]}</a>'
                           for locale, pack in PACKS.items())
        write(stage, page("en-US", "Private OCF locale previews", f'<h1>Private OCF locale previews</h1>{links}'))
        (stage / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
        (stage / "private-locale-receipt.json").write_text(json.dumps({
            "schema": 1, "core": CORE, "publicActivation": False, "locales": receipts,
        }, sort_keys=True, indent=2) + "\n")
        stage.rename(output)
    return receipts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("audio", "core", "english", "output"):
        parser.add_argument(f"--{option}", required=True, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps({locale: len(x["guides"]) for locale, x in build(**vars(args)).items()}, sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
