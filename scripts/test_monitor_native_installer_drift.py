import json
import unittest
from copy import deepcopy
from hashlib import sha256

from monitor_native_installer_drift import observations
from reconcile_native_installer_links import ABI, SIGNER, names, tag, url, read_pins


class SameTagInstallerDrift(unittest.TestCase):
    def setUp(self):
        self.floors = read_pins()
        self.v = max(self.floors.values()) + 1
        self.release = {'id': 712, 'tag_name': tag(self.v), 'html_url': 'https://github.com/ocfproject-org/ocf-app/releases/tag/' + tag(self.v), 'draft': False, 'prerelease': True, 'published_at': '2027-01-01T00:00:00Z', 'assets': []}
        self.raw = {}

    def add(self, name, raw):
        record = {'id': len(self.release['assets']) + 11, 'name': name, 'size': len(raw), 'state': 'uploaded', 'browser_download_url': url(self.v, name), 'digest': 'sha256:' + sha256(raw).hexdigest()}
        self.release['assets'].append(record)
        self.raw[record['browser_download_url']] = raw
        return record

    def package(self, slot):
        name, checksum = names(slot, self.v)
        b = ('synthetic fixture ' + slot).encode()
        a = self.add(name, b)
        self.add(checksum, (a['digest'][7:] + '  ' + name + '\n').encode())
        return {'file': name, 'package': 'org.ocfproject.ocf.preview', 'abi': ABI.get(slot), 'build': 2000 + self.v, 'minimumSdk': 24, 'signerSha256': SIGNER, 'bytes': len(b), 'sha256': a['digest'][7:]}

    def result(self, seen=()):
        return observations([self.v], self.floors, seen, read=lambda u, _: self.raw[u], get=lambda v, read: (deepcopy(self.release), 'a' * 40))

    def test_late_signed_receipts_same_tag_and_dedup(self):
        self.package('linux-deb')
        first = self.result()['eligible_for_generator_review']
        self.assertEqual([r['slots'] for r in first], [['linux-deb']])
        prior = [r['asset_set_sha256'] for r in first]
        a, b, c = (self.package(s) for s in ('android-arm64', 'android-x64', 'android-armv7'))
        second = self.result(prior)
        self.assertEqual(second['eligible_for_generator_review'], [])
        self.assertEqual(len(second['pending']), 2)
        self.add('OCF-ANDROID-PREVIEW-UPDATE.json', json.dumps({'schema': 1, 'tag': tag(self.v), 'assets': [a, b]}).encode())
        third = self.result(prior)
        self.assertEqual([r['slots'] for r in third['eligible_for_generator_review']], [['android-arm64', 'android-x64']])
        self.add('OCF-ANDROID-PREVIEW-UPDATE-ARMV7.json', json.dumps({'schema': 1, 'tag': tag(self.v), 'assets': [c]}).encode())
        fourth = self.result(prior)
        self.assertEqual([r['slots'] for r in fourth['eligible_for_generator_review']], [['android-arm64', 'android-x64'], ['android-armv7']])
        self.assertFalse(fourth['publication_authorized'])
        self.assertEqual(self.result(prior + [r['asset_set_sha256'] for r in fourth['eligible_for_generator_review']])['eligible_for_generator_review'], [])

    def test_wrong_receipt_not_eligible(self):
        a, b = (self.package(s) for s in ('android-arm64', 'android-x64'))
        a['abi'] = 'wrong'
        self.add('OCF-ANDROID-PREVIEW-UPDATE.json', json.dumps({'schema': 1, 'tag': tag(self.v), 'assets': [a, b]}).encode())
        r = self.result()
        self.assertEqual(r['eligible_for_generator_review'], [])
        self.assertIn('does not attest', r['pending'][0]['reason'])


if __name__ == '__main__':
    unittest.main()
