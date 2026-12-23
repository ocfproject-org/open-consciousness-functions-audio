import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from historical_morning_translations import SOURCE, TRANSLATIONS, project, read_pack


class HistoricalMorningTranslations(unittest.TestCase):
    def test_all_originals_remain_available_beside_each_localized_reading(self):
        pack, originals = read_pack()
        self.assertEqual(len(originals), 65)
        self.assertEqual(len({row['title'] for row in originals.values()}), 55)
        for tag in ('es', 'pt-BR'):
            output = project(tag, pack, originals)
            self.assertEqual(len(output['rows']), 65)
            self.assertEqual(sum(x['evidence'] == 'archive-command' for x in output['rows'].values()), 12)
            for stable_id, row in output['rows'].items():
                old = originals[stable_id]
                self.assertEqual((row['original'], row['role'], row['notation']), (old['text'], old['role'], old['notation']))
        for tag in ('en', 'en-US', 'pt-PT', 'fr'):
            self.assertIsNone(project(tag, pack, originals))

    def test_fails_closed_on_additional_alias_missing_row_or_wrong_numeric_command(self):
        pack = json.loads(TRANSLATIONS.read_bytes())
        with tempfile.TemporaryDirectory(prefix='ocf-hplus-test-') as temp:
            target = Path(temp) / 'draft.json'
            for mutate in (
                lambda doc: doc['rows'].pop('hplus-attention-booklet'),
                lambda doc: doc['rows'].update({'hplus-unknown-excluded-alias': doc['rows']['hplus-attention-booklet']}),
                lambda doc: doc['rows']['hplus-ocf-cmd-bod-003-legacy-01']['es'].update(cue='Activa: 55516'),
                lambda doc: doc['source'].update(sha256='0' * 64),
                lambda doc: doc['rows']['hplus-attention-booklet'].update(en={'cue': 'changed'}),
            ):
                changed = copy.deepcopy(pack)
                mutate(changed)
                target.write_text(json.dumps(changed), encoding='utf-8')
                with self.assertRaises(ValueError):
                    read_pack(SOURCE, target)
        self.assertEqual(pack['source']['sha256'], hashlib.sha256(SOURCE.read_bytes()).hexdigest())


if __name__ == '__main__':
    unittest.main()
