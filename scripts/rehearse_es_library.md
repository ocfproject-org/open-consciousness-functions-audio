# Spanish library repair admission

This is a post-admission overlay, not a separate deployer. The existing Pages
workflow first builds and checks its normal compact EN/ES artifact and then
composes and admits Brazilian Portuguese as usual. The Spanish patch is applied
to that fresh result. It does **not** use a historical Actions artifact in
production, change the Portuguese admission, replace the Spanish base stage pin
with a staging tree that already includes Portuguese routing, or publish from a
separate workflow. The one deployment step remains unchanged.

The pinned staging merge is `c903c09ad70ef30bf58bd46ab982a591665ef0cb`
(staging PR #39). The admission lists exactly the Spanish paths that commit
changed and pins each file. No English, Portuguese, app-facing catalog/data,
existing Spanish stereo page, or compact language selector can change. The
overlay resolves staged asset paths on the official root, retains the admitted
language form and route targets per page and checks unchanged original audio
URLs, audio locales, source lists and edition transcript locations.

The #125 composite baseline is
`60766722530750085622ae75df4da890a0a2cc3bac6e13eb5213f9d8fc6ddb14`.
The verified root output is
`814d1b1103a6ba20c0cdb9be855d06527ed49d7ef735822c4c6230f487d87781`.
The patch covers 90 Spanish paths; 1,011 existing files remain byte-identical.

Browser acceptance starts from the Spanish home and uses visible paths to the
standalone script, Downloads, and Browse. It verifies the exact 52-event script
matching the TXT download, 178 recording cards and all original file identities,
Spanish cue search, historical edition and FLAC selection, and the separate
Access to Energy close command. Existing Portuguese checks exercise six
viewport widths and real Smart Play FLAC range/playback after adding the overlay.
The same Spanish test can target public staging with
`STAGE_URL=https://ocfproject-org.github.io/ocf-website-staging/`.

## Reproduce or refresh without publishing

Run the existing Brazilian Portuguese official-root rehearsal from
[its runbook](rehearse_pt_br_official_rollout.md). With the resulting candidate
directory `ADMITTED_PT` and clean Spanish stage checkout at the pinned two-commit
history, run:

```sh
python scripts/es_library_admission.py docs/localization/es-library-admission.json \
  ADMITTED_PT SPANISH_STAGE NEW_OUTPUT
node scripts/test_es_library_official.cjs NEW_OUTPUT
node scripts/test_pt_br_official_routes.cjs NEW_OUTPUT
node scripts/test_pt_br_official_smart_play.cjs ADMITTED_PT NEW_OUTPUT
```

If only the Spanish repair changes, review its exact Spanish diff and regenerate
the source pins. If shared audio or Portuguese changes, follow the #125 refresh
process first and recheck that the affected Spanish pages still preserve their
original media. Do not copy over an edited upstream Spanish page by just
rewriting its digest. Reconcile the surgical patch first. Use `--measure` only in
local independent rehearsal to calculate the new candidate tree pin, repeat all
three browser checks, and update the two admission digests in review. Pages
always checks the independently admitted digest; it never runs `--measure`.
Unrelated changes outside the repaired Spanish paths are not rewritten.

The draft leaves `enabled: false`: a Pages pull request rehearses the repair
but does not deploy; a production run selects the unchanged Portuguese artifact.
Only an explicitly reviewed enablement may select the repaired artifact after
all gates pass. An EN/ES-only rollback disables both overlays. To roll back only
this repair, turn off its flag and leave Portuguese enabled.
