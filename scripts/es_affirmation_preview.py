"""Install nondeployable affirmation routes into the existing Spanish preview."""
import json
from pathlib import Path
import shutil
import subprocess

ROUTES = ("affirmations", "my-morning")

# Stage-only lexical bindings. English source files are never edited.
CONTENT = {
    "Affirmation library": "Biblioteca de afirmaciones",
    "Filter by category": "Filtrar por categoría",
    "Search affirmations": "Buscar afirmaciones",
    "All categories": "Todas las categorías",
    "Clear filters": "Borrar filtros",
    "Add my own line": "Añadir mi propia afirmación",
    "Manage favorites": "Administrar favoritos",
    "Done managing favorites": "Terminar de administrar favoritos",
    "Save to My Morning": "Guardar en Mi mañana",
    "Remove from My Morning": "Quitar de Mi mañana",
    "Nothing changes until you save.": "No se aplicarán cambios hasta que guardes.",
    "Edit my line": "Editar mi afirmación",
    "My affirmation": "Mi afirmación",
    "Save line": "Guardar afirmación",
    "Cancel": "Cancelar",
    "Collection": "Colección",
    "Category": "Categoría",
    "Favorite: ": "Favorito: ",
    "Edit: ": "Editar: ",
    "Remove: ": "Eliminar: ",
    " · Showing ": " · Se muestran ",
    "matching lines": "afirmaciones encontradas",
    " more lines": " afirmaciones más",
    "Show ": "Mostrar ",
    "Edit": "Editar",
    "Remove": "Eliminar",
    "Loading optional local tools…": "Cargando herramientas locales opcionales…",
    "Privacy and writing tips": "Privacidad y consejos de escritura",
    "Privacy": "Privacidad",
    "Archived starter": "Ejemplo inicial archivado",
    "Archived line": "Afirmación archivada",
    "My own line": "Mi propia afirmación",
}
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
    shell = json.loads((repo / "docs/localization/drafts/es/shell-messages.json").read_text())
    messages = {**CONTENT, **{pair[0]: pair[1] for pair in shell["messages"].values()}}
    src = repo / "site/assets/js/affirmations.js"
    script = src.read_text()
    anchor = "  const model=window.ocfAffirmationsState, data=model.data;"
    if script.count(anchor) != 1 or script.count("...data.lines") != 2:
        raise ValueError("Affirmation display binding changed; review the Spanish stage")
    overlay = (repo / "scripts/es_affirmation_display_overlay.js").read_text()
    script = bind(script, messages).replace(anchor, anchor + "\n" + overlay).replace("...data.lines","...displayLines")
    pack = subprocess.check_output(["node", str(repo / "scripts/stage_es_affirmations.cjs")], cwd=repo, text=True)
    assets = target / "practice-assets"
    shutil.copytree(english / "assets", assets, ignore=shutil.ignore_patterns("*.mp3","*.flac","*.wav","*.opus"))
    # Use the repository code, not cached preview JavaScript.
    for f in (repo / "site/assets/js").glob("*.js"):
        shutil.copyfile(f, assets / "js" / f.name)
    (assets / "js/es-preview-affirmations.js").write_text("window.ocfStagedSpanishAffirmations="+pack.strip()+";\n")
    (assets / "js/affirmations-es.js").write_text(script)
    for route in ROUTES:
        content = (english / route / "index.html").read_text()
        import re
        content = re.sub(r'(<html[^>]+lang=")en[^"]*', r'\g<1>es', content)
        content = content.replace("../assets/", "../practice-assets/")
        content = content.replace("js/affirmations.js","js/affirmations-es.js")
        content = content.replace("<head>", '<head><meta name="robots" content="noindex,nofollow,noarchive"><script src="../practice-assets/js/es-preview-affirmations.js"></script>', 1)
        if 'lang="es"' not in content or "es-preview-affirmations.js" not in content or "affirmations-es.js" not in content:
            raise ValueError("Generated affirmation HTML no longer matches the stage contract")
        content = bind(content, messages)
        for en, es in messages.items():
            content = content.replace(">" + en + "<", ">" + es + "<")
        dest = target / route
        dest.mkdir()
        (dest / "index.html").write_text(content)
