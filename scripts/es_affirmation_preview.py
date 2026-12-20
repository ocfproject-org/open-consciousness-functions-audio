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
    "Gratitude & opportunity": "Gratitud y oportunidades",
    "Self-kindness & body respect": "Amabilidad hacia uno mismo y respeto por el cuerpo",
    "Affirmation pages": "Páginas de afirmaciones",
    "All": "Todas",
    "Public": "Públicas",
    "Current": "Actuales",
    "Archive": "Archivo",
    "Custom": "Propias",
    "Your lines stay in this browser. Private backup and reset are in Preferences; backups may contain personal text. Nothing is uploaded.": "Tus afirmaciones se quedan en este navegador. Puedes hacer una copia privada o restablecer los datos en Preferencias. Las copias pueden incluir texto personal. No se sube nada.",
    "Affirmations and My Morning need JavaScript. No personal lines are included in this page or sent to a server.": "Afirmaciones y Mi mañana necesitan JavaScript. Esta página no incluye afirmaciones personales ni las envía a un servidor.",
    "♥ saves a favorite to My Morning. Favorites are saved in this browser.": "♥ añade un favorito a Mi mañana. Los favoritos se guardan en este navegador.",
    "Your morning affirmation list is empty. Choose hearts in the library or add a line of your own.": "Tu lista de afirmaciones de la mañana está vacía. Marca favoritos en la biblioteca o añade una afirmación propia.",
    "No lines match. Try another word or clear the filters.": "No se encontraron afirmaciones. Prueba otra palabra o borra los filtros.",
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
    messages.update(json.loads((repo / "docs/localization/drafts/es/affirmation-stage-controls.json").read_text()))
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
    script = script.replace("`${items.length} saved ${items.length===1?'line':'lines'} on this device`", "`${items.length} ${items.length===1?'afirmación guardada':'afirmaciones guardadas'} en este dispositivo`")
    (assets / "js/affirmations-es.js").write_text(script)
    for relative in ("preferences-backup", "morning", "learned", "docs", "editions"):
        source = (repo / f"site/assets/js/{relative}.js").read_text()
        translated = bind(source, messages)
        if relative == "docs":
            translated = translated.replace(
                "const label = preference[0].toUpperCase() + preference.slice(1);",
                "const label = {system:'del sistema',light:'claro',dark:'oscuro',black:'negro'}[preference];",
            ).replace('`Theme: ', '`Tema: ').replace('`Color theme: ', '`Tema de color: ').replace('. Activate to change.`', '. Activa para cambiar.`')
        if relative == "editions":
            translated = translated.replace('`Edition ', '`Edición ').replace('`Latest (', '`Más reciente (')
        if relative == "learned":
            for en, es in ((" learned functions ·", " funciones aprendidas ·"), (" favorites ·", " favoritos ·"),
                           (" to do ·", " pendientes ·"), (" custom affirmations ·", " afirmaciones propias ·"),
                           (" My Morning favorites`", " favoritos de Mi mañana`")):
                translated = translated.replace(en, es)
        if source == translated:
            raise ValueError(f"No Spanish bindings applied to {relative}")
        (assets / f"js/{relative}-es.js").write_text(translated)

    for route in ROUTES:
        content = (english / route / "index.html").read_text()
        import re
        content = re.sub(r'(<html[^>]+lang=")en[^"]*', r'\g<1>es', content)
        content = content.replace("../assets/", "../practice-assets/")
        content = content.replace("js/affirmations.js","js/affirmations-es.js")
        for name in ("preferences-backup", "morning", "learned", "docs", "editions"):
            content = content.replace(f"js/{name}.js", f"js/{name}-es.js")

        content = content.replace("<head>", '<head><meta name="robots" content="noindex,nofollow,noarchive"><script src="../practice-assets/js/es-preview-affirmations.js"></script>', 1)
        if 'lang="es"' not in content or "es-preview-affirmations.js" not in content or "affirmations-es.js" not in content:
            raise ValueError("Generated affirmation HTML no longer matches the stage contract")
        content = bind(content, messages).replace(" / AUDIO &amp; GUIDES", " / AUDIO Y GUÍAS")
        for en, es in messages.items():
            content = re.sub(r">" + re.escape(en) + r"(\s*)<", lambda m: ">" + es + m[1] + "<", content)
        dest = target / route
        dest.mkdir()
        (dest / "index.html").write_text(content)
