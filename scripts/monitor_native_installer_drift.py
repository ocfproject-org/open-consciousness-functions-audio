#!/usr/bin/env python3
"""Read-only eligibility observations for later installer candidate generation."""
import argparse
import json
from pathlib import Path

from reconcile_native_installer_links import (
    PAIR_ABI, asset_record, checked_checksum, digest, names, public_identity,
    public_read, public_release, read_pins, require, tag, verify_android_receipt,
)

GROUPS = (tuple(PAIR_ABI), ('android-armv7',), ('linux-deb',),
          ('windows-setup',), ('windows-zip',))


def observations(versions, floors, seen=(), *, read=public_read, get=public_release):
    """No package transfer, candidate write or admission. Only verify metadata,
    checksums and exact Android receipts; generator still verifies all bytes.
    """
    require(0 < len(versions) <= 50 and all(type(v) is int and v > 0 for v in versions),
            'Expected bounded observed public versions')
    releases = {v: get(v, read=read) for v in sorted(set(versions))
                if v > min(floors[s] for group in GROUPS for s in group)}
    ready, pending = [], []
    for group in GROUPS:
        high = max(floors[s] for s in group)
        choices = [v for v, (release, _) in releases.items() if v > high and any(
            a['name'] == names(s, v)[0] for s in group for a in release['assets'])]
        if not choices:
            continue
        v = max(choices)
        release, commit = releases[v]
        assets = {a['name']: a for a in release['assets']}
        pairs = {}
        try:
            for slot in group:
                p, c = names(slot, v)
                require(p in assets and c in assets, 'Public package/checksum pair missing')
                package, checksum = (asset_record(assets[n], tag(v), n) | {'id': assets[n]['id']} for n in (p, c))
                checked_checksum(read(checksum['url'], min(checksum['bytes'], 8192)), checksum, package)
                pairs[slot] = {'package': package, 'checksum': checksum}
            receipt = verify_android_receipt(release, v, pairs, read, armv7=group == ('android-armv7',)) if group[0].startswith('android-') else None
        except (ValueError, OSError) as error:
            pending.append({'version': v, 'slots': list(group), 'reason': str(error)})
            continue
        identity = {'version': v, 'slots': list(group), 'commit': commit,
                    'release_id': release['id'], 'pairs': pairs, 'receipt': receipt}
        key = digest(json.dumps(identity, sort_keys=True, separators=(',', ':')).encode())
        if public_identity(get(v, read=read)) != public_identity((release, commit)):
            pending.append({'version': v, 'slots': list(group), 'reason': 'Public inventory changed during observation'})
            continue
        if key not in seen:
            ready.append(identity | {'asset_set_sha256': key})
    return {'eligible_for_generator_review': ready, 'pending': pending,
            'package_bytes_verified': False, 'publication_authorized': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--version', type=int, action='append', required=True,
                   help='Actually observed public prerelease version, repeat as needed')
    p.add_argument('--seen', type=Path, help='Optional JSON list of asset-set hashes already queued or deployed')
    a = p.parse_args()
    seen = json.loads(a.seen.read_text()) if a.seen else []
    require(isinstance(seen, list) and all(isinstance(s, str) and len(s) == 64 for s in seen), 'Invalid prior asset-set hashes')
    print(json.dumps(observations(a.version, read_pins(), seen), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
