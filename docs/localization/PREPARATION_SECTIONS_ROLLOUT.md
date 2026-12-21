# Equivalent Preparation section links

The filed staging change preserves the existing Spanish and Brazilian Portuguese
transcript IDs and maps between them on language changes. English has no
corresponding transcript; the mapped English destination is its existing Listen
section. Shared/unknown fragment behavior and saved language settings are kept.

The separate Pages admission is disabled by default. The pull request rehearses
it from the current admitted Practice UI artifact with exact staging commit,
parent, checked-in source file digests, and input/output tree digests. The only
permitted difference is the route config in the three Preparation pages and
one scoped runtime asset. The existing shared runtime, app data, audio and
transcripts remain unchanged. There is one Pages deployment job, which must
skip on all pull-request runs.

Before switching the admission on, verify the exact PR proof and browser checks,
verify production authorization and branch merge gates, and recheck pins if an
upstream Pages artifact changed. After the authorized production workflow,
verify normal public ES→PT-BR, PT-BR→ES, both→EN, and shared Listen links. Do not
use an old artifact or a standalone workflow to deploy.
