# Private learned tracking

Learning is an explicit personal self-report. Listening, opening a page, choosing an
edition, and playback completion never mark or update it. Tracking is off until the
visitor enables it. This feature has no account, backend, telemetry, or network
writes. Progress and learned filters never enter URLs, session storage, or window
names. The browser fetches only the same public learning-data projection for every
visitor. People sharing a browser can see its records; exported backups also contain
private interests.

## Compact controls

Favorite (heart), Learned (circle/check), and To Do (box/check) are independent
44-pixel buttons with short visible labels, accessible names, focus outlines and pressed states.
Favorite and To Do toggle only after explicit opt-in. Learned opens a native dialog;
it never silently toggles off an existing version. Save is explicit; Cancel, Escape
and history navigation discard the pending choice. Remove individual saved versions
inside the dialog with confirmation. Preferences owns opt-in, backups and reset.

The dialog defaults to the global edition (latest resolves to the current catalog),
or the exact edition of a clicked Browse card. An unrelated saved historical record
never determines the target. Choosing an edition inside the dialog does not change
the global preference. Guide-only and external Preparation remain explicit options.
Browse and Quick Reference combine personal-state filters and stable state-first
sorting with existing search and edition filters. Older browsers without atomic DOM
moves defer sorting while a card is focused or playing, preserving playback.

## Authority and identity

`learned_site.py` derives `assets/data/learning.json` from the existing pinned public
guide export and verified release catalog. This generated projection is not an
independent canonical registry. Its URL carries a content digest to prevent mixing
cached data with a later page build. The source repository, audio manifests,
recordings, transcripts, cues, release links and checksums remain unchanged.

Each saved function version records:

- Stable function ID and explicit self-report timestamp.
- Current website guide commit, locale, tracked public-field snapshot and SHA-256.
- Either an explicit guide-only choice or the visitor's explicitly selected audio
  tag, edition, locale, voice ID, recording source commit, frozen render snapshot,
  master digest and immutable audio asset IDs/formats/digests where published.

The guide snapshot includes reviewed description, reviewed active-command display
and spoken cues, usage/explanation, command roles/designations, effect and invocation
scope, public procedure status and documented steps, structural lifecycle fields,
reviewed lifecycle descriptions, and public safety notes. Text is NFC-normalized
with whitespace collapsed; JSON uses sorted keys and compact UTF-8 serialization.
The shared Unicode test vector verifies Python/JavaScript hashing parity.

It excludes common-use examples, tags, titles, relationships, historical commands,
draft content, unspecified lifecycle descriptions, raw YAML hashes and source
commits from the fingerprint. This is an incomplete guide-field comparison, not a
proof of material teaching or spoken equivalence. Guide commit changes alone never
make a saved edition stale. In particular, current guide `c79421a` and audio 0.2.0's
`3bcb8c1` plus frozen render snapshot are separate identities; additional common-use
examples do not change the fingerprint.

A newer published numeric edition with the same locale/voice gets “teaching changes
not verified” and a link to its verified release notes. A differing saved guide
snapshot can display old/current fields as plain text and fixed source-commit
links. Imported snapshots are explicitly unverified personal claims. A saved audio
identity absent from the current catalog, including the same tag with a different
digest, is labeled unverified and retained. No guide or catalog change automatically
unlearns, replaces or upgrades a record. Save another version deliberately.

Preparation is separate from the 58 functions. OCF Preparation requires an explicit
recording choice. Official Human Plus preparation is a separate self-report with
unknown external edition/date unless supplied. It assigns no OCF edition and makes
no equivalence claim. Existing canonical preparation exception wording is unchanged.

## Storage and backups

The `ocf-learned:v1` settings key stores schema 1 and a random epoch. Each immutable
version uses `ocf-learned:v1:record:<epoch>:<identity-derived-id>`. Separate keys
avoid whole-list lost updates between tabs; identity-derived keys deduplicate the
same version. A reset disables tracking before removing records. Async saves
recheck the epoch after validation, so an intervening reset is respected. Storage
and page-show events refresh the view without writing cached lists back. Concurrent
save versus removal of the very same identity is last-operation-wins; unrelated
versions are preserved. This is browser storage, not a transactional database.

The Saved items section uses schema 4, or schema 5 when a routine includes
original Human Plus cues. Legacy schema 1 to 3 files remain accepted; schema 1
only restores learned versions and leaves existing Favorite/To Do marks intact. Old learned records and settings are unchanged. Flags are separate
`ocf-learned:v1:flag:<epoch>:<subject>:<kind>` keys, each exactly `{subject, kind}`,
where kind is `favorite` or `todo`. Imports merge marks without clearing existing
states; at most 120 marks are accepted. Reset clears both record and flag keys.
The former UI cannot import schema 2; keep an older backup if rolling back the UI.

The learned record shape is unchanged. Each record has exactly
`id`, `subject`, `markedAt`, `guide`, `recording`, and `external` fields. Import rejects
unknown/future schemas, unknown subjects, extra fields, invalid types/identities,
invalid snapshot hashes, duplicate identities, oversized input and malformed JSON
before changing anything. Limits: 2 MiB backup, 500 records, 64,000 serialized
characters per record, 256 tracked fields, bounded strings. Preview shows additions
and duplicates; a separate explicit confirmation merges only new versions. Imported
IDs cannot overwrite different versions. Text is always rendered with `textContent`;
no imported HTML or arbitrary URLs become active. Unsupported future/removed IDs
need a future migration; they are rejected with a clear message, not silently lost.

Remove and reset require deliberate confirmation. Corrupt stored records are
reported and skipped without deleting them. A corrupt/future settings schema needs
an explicit reset. Export includes the readable active records only.

If browser storage is blocked or runs out of quota, new changes remain in memory
for the current page only, with a visible warning. Previously persisted versions
are not overwritten. A partially persisted import can be safely retried because
identity keys deduplicate; all validated records remain available in the current
page's memory. Export before leaving. A failed deletion/reset explicitly warns that
browser copies could not be fully removed; browser site-data controls are needed.
No persistence claim is made for memory fallback.

## Integration and validation

New files own projection, UI, scoped styles and tests. Builder touchpoints are one
installation call before asset hashing and stable-ID attributes on static directory
cards / Quick Reference rows. `app.js` and `docs.js` compose their existing filters
with a page-local learned predicate and react to one event. Active unmatched players
retain the existing pin behavior. A small `ocfPreferences.open(trigger)` hook preserves focus return from icons.
`editions.js`, onboarding, navigation, downloads,
source pins, releases and narration are unchanged. One validation-workflow step runs
the new dependency-free Node checks; Python and browser suites discover their new
tests automatically.

Run:

```sh
python -m unittest discover -s scripts -p 'test_*.py'
node scripts/test_learned.js
# Also validate every generated guide/recording identity:
SITE_DIR=verified-site node scripts/test_learned.js
# After the usual pinned build:
SITE_DIR=verified-site GUIDE_EXPORT=public-guide-export.json npm run test:browser
```

The feature composes with the shared Preferences dialog and presentation guidance.
Review the combined build and required CI before merging; this feature does not
change or republish audio releases.

## Site backup

Open **Preferences → Site backup** to export or restore a local JSON file.
Site and audio preferences, Smart Play settings and Saved items are all selected
by default. Edit the selection to exclude a scope. A multi-scope file has exact
shape `{kind:"ocf-site-backup",schema:1,sections:{...}}`, with only the selected
keys `settings`, `smartPlay`, and `library`. Selecting one scope produces its
original standalone schema; all three older standalone formats still import.

- `settings` uses `{schema:1,kind:"ocf-site-preferences",theme,edition,format}`
  (16 KiB limit). Theme, published edition/Latest, and MP3/FLAC apply via the
  existing controllers.
- `smartPlay` uses `{schema:1,kind:"ocf-smart-play-preferences",default,sessions}`
  (128 KiB serialized section limit). It restores the default and merges saved
  session choices, without changing other sessions.
- `library` uses the saved-items schemas above (2 MiB limit). Records, flags,
  affirmations and routine entries merge; backups with only older fields do
  not clear data omitted by those formats.

All included scopes are validated before users can confirm; cancel or close
Preferences to discard the preview. An invalid file writes nothing. Browser
storage can fail after a valid confirmation; completed scopes and the error
are reported separately. Imports are not a cross-scope database transaction.
Search, playback, URLs and device-specific stereo check results are excluded.
Files stay local and may contain personal text; nothing is uploaded.

Browse search uses the same bounded ranking as Downloads: exact names/current cues,
then prefixes, other direct matches and descriptive matches; typo suggestions appear
only without a direct match. Leading PLUS is optional for cue matching. Relevance
precedes personal sorting; private-state and edition filters constrain the candidates
first. Clearing the query restores personal/original order. Search hides introductory
and empty export panels without clearing selections or progress. Nonempty file
selections remain reviewable and removable. Active audio and focused
cards retain their existing continuity rules; Surprise moves below search results and stays available without interrupting its player.
