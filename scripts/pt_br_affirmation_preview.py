"""Install nondeployable affirmation routes into the existing Brazilian Portuguese preview."""
import json
from pathlib import Path
import shutil
import subprocess

ROUTES = ("affirmations", "my-morning")

# Stage-only lexical bindings. English source files are never edited.
CONTENT = {}

def bind(text, messages):
    # Match full tokens in JS and text/attributes in HTML; never replace
    # identifiers, URLs, user data, or generated affirmation payload text.
    import re
    tokens = re.compile(r"(['`\"])([^'\n`\"]*)(\1)")
    def token(match):
        value = match[2]
        return match[1] + messages.get(value, value) + match[3]
    return tokens.sub(token, text)

def install(repo, target, english):
    english = Path(english).resolve()
    if not (english / "site-build-receipt.json").is_file():
        raise ValueError("Expected an existing generated English site with a build receipt")
    shell = json.loads((repo / "docs/localization/drafts/pt-BR/shell-messages.json").read_text())
    messages = {**CONTENT, **{pair[0]: pair[1] for pair in shell["messages"].values()}}
    messages.update(json.loads((repo / "docs/localization/drafts/pt-BR/affirmation-stage-controls.json").read_text()))
    src = repo / "site/assets/js/affirmations.js"
    script = src.read_text()
    anchor = "  const model=window.ocfAffirmationsState, data=model.data;"
    if script.count(anchor) != 1 or script.count("...data.lines") != 2:
        raise ValueError("Affirmation display binding changed; review the Brazilian Portuguese stage")
    overlay = (repo / "scripts/pt_br_affirmation_display_overlay.js").read_text()
    script = bind(script, messages).replace(anchor, anchor + "\n" + overlay).replace("...data.lines","...displayLines")
    pack = subprocess.check_output(["node", str(repo / "scripts/stage_pt_br_affirmations.cjs")], cwd=repo, text=True)
    assets = target / "practice-assets"
    shutil.copytree(english / "assets", assets, ignore=shutil.ignore_patterns("*.mp3","*.flac","*.wav","*.opus"))
    # Use the repository code, not cached preview JavaScript.
    for f in (repo / "site/assets/js").glob("*.js"):
        shutil.copyfile(f, assets / "js" / f.name)
    (assets / "js/pt-br-preview-affirmations.js").write_text("window.ocfStagedPtBrAffirmations="+pack.strip()+";\n")
    script = script.replace("`${items.length} saved ${items.length===1?'line':'lines'} on this device`", "`${items.length} ${items.length===1?'afirmação salva':'afirmações salvas'} neste dispositivo`")
    (assets / "js/affirmations-pt-br.js").write_text(script)
    for relative in ("preferences-backup", "morning", "learned", "docs", "editions"):
        source = (repo / f"site/assets/js/{relative}.js").read_text()
        translated = bind(source, messages)
        if relative == "docs":
            translated = translated.replace(
                "const label = preference[0].toUpperCase() + preference.slice(1);",
                "const label = {system:'do sistema',light:'claro',dark:'escuro',black:'preto'}[preference];",
            ).replace('`Theme: ', '`Tema: ').replace('`Color theme: ', '`Tema de cores: ').replace('. Activate to change.`', '. Ative para alterar.`')
        if relative == "editions":
            translated = translated.replace('`Edition ', '`Edição ').replace('`Latest (', '`Mais recente (')
        if relative == "learned":
            for en, es in ((" learned functions ·", " funções aprendidas ·"), (" favorites ·", " favoritos ·"),
                           (" to do ·", " tarefas pendentes ·"), (" custom affirmations ·", " afirmações pessoais ·"),
                           (" My Morning favorites`", " favoritos de Minha manhã`")):
                translated = translated.replace(en, es)
        if source == translated:
            raise ValueError(f"No Brazilian Portuguese bindings applied to {relative}")
        (assets / f"js/{relative}-pt-br.js").write_text(translated)

    for route in ROUTES:
        content = (english / route / "index.html").read_text()
        import re
        content = re.sub(r'(<html[^>]+lang=")en[^"]*', r'\g<1>pt-BR', content)
        content = content.replace("../assets/", "../practice-assets/")
        content = content.replace("js/affirmations.js","js/affirmations-pt-br.js")
        for name in ("preferences-backup", "morning", "learned", "docs", "editions"):
            content = content.replace(f"js/{name}.js", f"js/{name}-pt-br.js")

        content = content.replace("<head>", '<head><meta name="robots" content="noindex,nofollow,noarchive"><script src="../practice-assets/js/pt-br-preview-affirmations.js"></script>', 1)
        if 'lang="pt-BR"' not in content or "pt-br-preview-affirmations.js" not in content or "affirmations-pt-br.js" not in content:
            raise ValueError("Generated affirmation HTML no longer matches the stage contract")
        content = bind(content, messages).replace(" / AUDIO &amp; GUIDES", " / ÁUDIO E GUIAS")
        for en, es in messages.items():
            content = re.sub(r">" + re.escape(en) + r"(\s*)<", lambda m: ">" + es + m[1] + "<", content)
        dest = target / route
        dest.mkdir()
        (dest / "index.html").write_text(content)
