#!/usr/bin/env python3
"""Render isolated legal/support review routes. NEVER used by Pages deployment."""
from pathlib import Path
import argparse
import html
import json
import posixpath
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'docs/localization/apple-store-pages-review.json'
PREFIX = {'en': '', 'es': 'es', 'pt-BR': 'pt-br', 'fr': 'fr'}
LANGUAGE = {'en': 'English', 'es': 'Español', 'pt-BR': 'Português (Brasil)', 'fr': 'Français'}
NOTICE = {
    'en': 'REVIEW DRAFT — NOT PUBLISHED. No operative policy or effective date.',
    'es': 'BORRADOR EN REVISIÓN — NO PUBLICADO. Sin política vigente ni fecha de vigencia.',
    'pt-BR': 'RASCUNHO EM REVISÃO — NÃO PUBLICADO. Sem política vigente ou data de vigência.',
    'fr': 'PROJET EN RÉVISION — NON PUBLIÉ. Aucune politique ni date d’entrée en vigueur.',
}
LANGUAGE_LABEL = {'en': 'Language', 'es': 'Idioma', 'pt-BR': 'Idioma', 'fr': 'Langue'}
INSTALL_LABEL = {'en': 'Install OCF apps', 'es': 'Instalar las apps de OCF',
                 'pt-BR': 'Instalar os apps OCF', 'fr': 'Installer les apps OCF'}
ALLOWED_LINKS = {
    'https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement',
    'mailto:ocf-app@ocfproject.org', 'https://ocfproject.org/',
    'https://ocfproject.org/get-involved/#feedback', 'https://support.apple.com/',
}

def inline(value):
    value = html.escape(value)
    def link(match):
        label, url = match.groups()
        if url not in ALLOWED_LINKS:
            raise ValueError('unreviewed URL: ' + url)
        return f'<a href="{url}">{label}</a>'
    value = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, value)
    return re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', value)

def body(markdown):
    result = []
    for section in markdown.strip().split('\n\n'):
        if section.startswith('# '):
            result.append('<h1>' + inline(section[2:].replace('\n', ' ')) + '</h1>')
        elif '\n- ' in section:
            heading, *items = section.split('\n- ')
            result.append('<h2>' + inline(heading).replace('<strong>', '').replace('</strong>', '') + '</h2>')
            result.append('<ul>' + ''.join('<li>' + inline(i.replace('\n', ' ')) + '</li>' for i in items) + '</ul>')
        elif re.fullmatch(r'\*\*[^*]+\*\*', section):
            result.append('<h2>' + html.escape(section[2:-2]) + '</h2>')
        else:
            result.append('<p>' + inline(section.replace('\n', ' ')) + '</p>')
    return '\n'.join(result)

def route(locale, kind):
    prefix = PREFIX[locale]
    return (Path(prefix) if prefix else Path()) / f'apple-{kind}' / 'index.html'

def build(output, *, support_only=False):
    # Only a new, explicitly selected isolated review directory; no overlays.
    output = Path(output).resolve()
    if output.exists() or output == ROOT or ROOT in output.parents:
        raise ValueError('use a new directory outside the source checkout; production overlay forbidden')
    raw = json.loads(SOURCE.read_text(encoding='utf-8'))
    if raw['status'] != 'REVIEW_ONLY_NOT_PUBLISHED' or set(raw['locales']) != set(PREFIX):
        raise ValueError('review hold or locale set changed')
    for locale, fields in raw['locales'].items():
        for kind in (('support',) if support_only else ('privacy', 'support')):
            current = route(locale, kind)
            dest = output / current
            dest.parent.mkdir(parents=True, exist_ok=True)
            def rel(to):
                return html.escape(posixpath.relpath(to.as_posix(), current.parent.as_posix()))
            nav = ' '.join(f'<a hreflang="{other}" lang="{other}" href="{rel(route(other, kind))}">{LANGUAGE[other]}</a>' for other in PREFIX)
            sibling = 'support' if kind == 'privacy' else 'privacy'
            sibling_label = fields['supportTitle' if sibling == 'support' else 'title']
            title = fields['title' if kind == 'privacy' else 'supportTitle']
            install = (Path(PREFIX[locale]) if PREFIX[locale] else Path()) / 'native-apps/index.html'
            footer = (f'<a href="{rel(route(locale,sibling))}">{html.escape(sibling_label)}</a>'
                      if not support_only else f'<p role="note">{html.escape(fields["pending"])}</p>')
            # Standalone eight-page review remains self-contained. The optional
            # support-only overlay links to its independently pinned site base.
            install_link = (f'<a href="{rel(install)}">{html.escape(INSTALL_LABEL[locale])}</a>'
                            if support_only else '')
            dest.write_text(f"""<!doctype html>
<html lang="{locale}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{html.escape(title)} — OCF</title>
<style>body{{font:1.1rem/1.65 system-ui,sans-serif;max-width:48rem;margin:auto;padding:1rem;background:#081024;color:#edf6ff}}a{{color:#8addf3;overflow-wrap:anywhere}}nav{{display:flex;flex-wrap:wrap;gap:1em}}aside{{padding:1em;background:#32281a;color:#ffe7b8;border:1px solid #f2c26b}}h1{{line-height:1.2}}a:focus{{outline:3px solid #f2c26b}}</style>
</head><body><nav aria-label="{LANGUAGE_LABEL[locale]}">{nav}</nav><aside role="note">{NOTICE[locale]}</aside><main>{body(fields[kind])}</main><footer>{footer}{install_link}</footer></body></html>""", encoding='utf-8')
    return output

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', required=True, type=Path)
    args = p.parse_args()
    print(build(args.output))
