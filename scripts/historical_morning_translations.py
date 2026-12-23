"""Shared provisional display data. Not an authority for historical recordings."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'scripts/morning_originals.json'
TRANSLATIONS = ROOT / 'docs/localization/historical-human-plus-cues.json'
PREFIXES = {'es': 'Activa', 'pt-BR': 'Ative'}


def require(value, message):
    if not value:
        raise ValueError(f'Historical cue display translations: {message}')


def read_pack(source=SOURCE, translations=TRANSLATIONS):
    original = Path(source).read_bytes()
    reference = json.loads(original)
    pack = json.loads(Path(translations).read_bytes())
    require(pack['schema'] == 'ocf-historical-morning-cues/v1', 'schema')
    require(pack['status'] == 'provisional-reading-translation', 'not an original authority')
    require(pack['source']['sha256'] == hashlib.sha256(original).hexdigest(), 'unverified source revision')
    english = {row['id']: row for row in reference['rows']}
    require(len(english) == len(reference['rows']) == 65, 'expected 65 unique reviewed original IDs')
    require(set(pack['rows']) == set(english), 'missing ID, excluded alias, or unknown ID')
    for locale, prefix in PREFIXES.items():
        require(pack['conventions'][locale]['prefix'] == prefix, f'{locale} prefix')
    for stable_id, choices in pack['rows'].items():
        require(set(choices) == set(PREFIXES), f'{stable_id}: both locales required; never override English')
        digits = re.findall(r'\d+(?:-\d+)*', english[stable_id]['text'])
        for locale, row in choices.items():
            require(set(row) == {'title', 'cue'}, f'{stable_id}/{locale}: display fields only')
            require(isinstance(row['title'], str) and 0 < len(row['title']) <= 120, f'{stable_id}/{locale}: title')
            require(isinstance(row['cue'], str) and 0 < len(row['cue']) <= 240, f'{stable_id}/{locale}: cue')
            require(all(ord(c) >= 32 for c in row['title'] + row['cue']), f'{stable_id}/{locale}: unexpected control')
            require(row['cue'].startswith(PREFIXES[locale] + ': '), f'{stable_id}/{locale}: cue prefix')
            require(re.findall(r'\d+(?:-\d+)*', row['cue']) == digits, f'{stable_id}/{locale}: numerical cue changed')
    return pack, english


def project(locale, pack, original):
    """Build-only rendering data. English and unsupported locales get no overlay."""
    if locale not in PREFIXES:
        return None
    copy = pack['conventions'][locale]
    return {
        'status': pack['status'], 'locale': locale,
        'translation_label': copy['label'], 'original_label': copy['originalLabel'],
        'rows': {
            stable_id: {**pack['rows'][stable_id][locale],
                        'original': row['text'], 'notation': row['notation'],
                        'role': row['role'],
                        'evidence': 'archive-command' if row['archive_source_index'] is not None else 'project-recorded'}
            for stable_id, row in original.items()
        },
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--locale', choices=PREFIXES)
    args = parser.parse_args()
    document, originals = read_pack()
    if args.locale:
        print(json.dumps(project(args.locale, document, originals), ensure_ascii=False, indent=2))
    else:
        print(f'{len(originals)} original stable IDs; all ES and pt-BR display translations pass')
