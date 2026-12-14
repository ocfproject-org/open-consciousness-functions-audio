"""Static, personal-data-free shells for the optional affirmations helper."""


def _english_page(morning=False):
    title = "My Morning" if morning else "Affirmations"
    description = ("A quiet space for the lines you choose. Bookmark this page; your favorites stay on this device."
                   if morning else "Optional words for reflection. Choose what feels believable today, adapt it, or leave it aside.")
    return f'''<div class="affirmations-page" data-affirmations-view="{'morning' if morning else 'library'}">
<header class="page-intro"><h1>{title}</h1><p>{description}</p></header>
<nav class="affirmation-nav" aria-label="Affirmation pages"><a href="../affirmations/" {'aria-current="page"' if not morning else ''}>Affirmation library</a><a href="../my-morning/" {'aria-current="page"' if morning else ''}>My Morning</a></nav>
<details class="affirmation-help-details"><summary>Privacy{' and writing tips' if not morning else ''}</summary><p>Your lines stay in this browser. Private backup and reset are in Preferences; backups may contain personal text. Nothing is uploaded.</p>
{'<p class="affirmation-tip">Try a line you can believe: name a small choice within reach, in your own words. Present tense is optional. These prompts are not OCF instructions or promises of results.</p>' if not morning else ''}</details>
<div data-affirmation-controls hidden><button type="button" data-affirmation-add>Add my own line</button>
{'<p class="affirmation-help">♥ saves a favorite to My Morning. Favorites are saved in this browser.</p>' if not morning else ''}
{'<div class="affirmation-filters"><label>Search affirmations <input type="search" maxlength="200" data-affirmation-search></label><label>Category <select aria-label="Filter by category" data-affirmation-category><option value="">All categories</option></select></label><button type="button" data-affirmation-clear>Clear filters</button></div>' if not morning else ''}</div>
<p data-affirmation-status role="status" tabindex="-1">Loading optional local tools…</p><p data-affirmation-count></p><ul class="affirmation-list" data-affirmation-list></ul>
<noscript><p>Affirmations and My Morning need JavaScript. No personal lines are included in this page or sent to a server.</p></noscript></div>
<link rel="stylesheet" href="../assets/css/affirmations.css"><script src="../assets/js/affirmations.js" defer></script>'''


# Only private preview callers select these languages. The canonical site uses English.
_LOCALE_TEXT = (
    ("My Morning", "Mi mañana", "Minha manhã"),
    ("Affirmations", "Afirmaciones", "Afirmações"),
    ("A quiet space for the lines you choose. Bookmark this page; your favorites stay on this device.", "Un espacio tranquilo para tus afirmaciones. Guarda esta página en marcadores; tus favoritos se quedan en este dispositivo.", "Um espaço tranquilo para as afirmações que você escolhe. Adicione esta página aos favoritos; suas afirmações favoritas ficam neste dispositivo."),
    ("Optional words for reflection. Choose what feels believable today, adapt it, or leave it aside.", "Palabras opcionales para reflexionar. Elige lo que te resulte creíble hoy, adáptalo o déjalo de lado.", "Palavras opcionais para reflexão. Escolha o que parece possível acreditar hoje, adapte ou deixe de lado."),
    ("Affirmation pages", "Páginas de afirmaciones", "Páginas de afirmações"),
    ("Affirmation library", "Biblioteca de afirmaciones", "Biblioteca de afirmações"),
    ("Privacy", "Privacidad", "Privacidade"),
    ("Privacy and writing tips", "Privacidad y consejos de escritura", "Privacidade e dicas de escrita"),
    ("Your lines stay in this browser. Private backup and reset are in Preferences; backups may contain personal text. Nothing is uploaded.", "Tus afirmaciones se quedan en este navegador. Encontrarás la copia de seguridad privada y la opción de restablecer en Preferencias. Las copias pueden contener texto personal. No se sube nada.", "Suas afirmações ficam neste navegador. O backup privado e a opção de redefinir ficam em Preferências. Os backups podem conter texto pessoal. Nada é enviado."),
    ("Try a line you can believe: name a small choice within reach, in your own words. Present tense is optional. These prompts are not OCF instructions or promises of results.", "Prueba con una frase que te resulte creíble: nombra con tus propias palabras una pequeña elección que esté a tu alcance. Usar el presente es opcional. Estas sugerencias no son instrucciones de OCF ni promesas de resultados.", "Experimente uma frase em que você consiga acreditar: use suas próprias palavras para nomear uma pequena escolha ao seu alcance. Usar o presente é opcional. Estas sugestões não são instruções do OCF nem promessas de resultados."),
    ("Add my own line", "Añadir mi propia afirmación", "Adicionar minha própria afirmação"),
    ("♥ saves a favorite to My Morning. Favorites are saved in this browser.", "♥ guarda una afirmación en Mi mañana. Tus favoritos se guardan en este navegador.", "♥ salva uma afirmação em Minha manhã. Seus favoritos ficam neste navegador."),
    ("Search affirmations ", "Buscar afirmaciones ", "Buscar afirmações "),
    ("Category ", "Categoría ", "Categoria "),
    ("Filter by category", "Filtrar por categoría", "Filtrar por categoria"),
    ("All categories", "Todas las categorías", "Todas as categorias"),
    ("Clear filters", "Borrar filtros", "Limpar filtros"),
    ("Loading optional local tools…", "Cargando herramientas locales opcionales…", "Carregando ferramentas locais opcionais…"),
    ("Affirmations and My Morning need JavaScript. No personal lines are included in this page or sent to a server.", "Afirmaciones y Mi mañana requieren JavaScript. Esta página no incluye afirmaciones personales ni las envía a un servidor.", "Afirmações e Minha manhã precisam de JavaScript. Nenhuma afirmação pessoal é incluída nesta página nem enviada a um servidor."),
)

def page(morning=False, *, preview_locale=None):
    """Render the same shell with explicit, preview-only static labels."""
    original = _english_page(morning)
    if preview_locale is None:
        return original
    if preview_locale not in ("es", "pt-BR"):
        raise ValueError("Unknown affirmation preview locale")
    language_index = 1 if preview_locale == "es" else 2
    from html import escape
    from re import sub
    translations = {row[0]: escape(row[language_index]) for row in _LOCALE_TEXT}
    # Match whole original text nodes and aria-label values only, never URLs,
    # identifiers, or already translated text. There is no user content here.
    original = sub(r'>([^<>]+)<', lambda m: ">" + translations.get(m[1], m[1]) + "<", original)
    original = sub(r'aria-label="([^"]+)"',
                   lambda m: 'aria-label="' + translations.get(m[1], m[1]) + '"', original)
    return original.replace("data-affirmations-view=",
                            f'data-affirmations-locale="{preview_locale}" data-affirmations-view=', 1)
