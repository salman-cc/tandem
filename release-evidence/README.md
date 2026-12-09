# Release evidence — templates and handling

**All directories and templates are pending execution.** Their existence is
not evidence of a test pass or approval. Start at
[`docs/EXTERNAL_RELEASE_HANDOFF.md`](../docs/EXTERNAL_RELEASE_HANDOFF.md).
`BASELINE.md` captures the actual Phase 7 pre-handoff state.

| Location | Intended sanitized records |
|---|---|
| `android/` | SDK preflight, build, lint, unit and device networking |
| `signing/` | APK digest, verified certificate and independent comparison |
| `gnome/`, `hyprland/` | per-case physical desktop reports |
| `installer/` | target filesystem, recovery and power-loss records |
| `github-ci/` | run URLs, contexts, protection review |
| `summaries/` | release decision and approvals |

Copy [`RECORD_TEMPLATE.md`](RECORD_TEMPLATE.md) to a **new uniquely named**
file per case (e.g. `android/2026-12-09-device-fallback.md`); never overwrite
another operator's evidence. Copy `summaries/ACCEPTANCE_TEMPLATE.md` for a new
candidate. Record the exact source commit **and** whether there are uncommitted
changes; for an unpublished worktree use a securely shared, reviewed snapshot
and content hashes, not HEAD alone. Reviewer and operator must confirm identity
of the same candidate across environments.

Collect raw logs outside this repository in a private access-controlled
location. Before sharing, sanitize them; do not record QR codes, pairing keys,
private keys, keystores, passwords, tokens, network addresses, device serials,
personal data, or sensitive screen contents. Signing fingerprints and artifact
hashes are acceptable after review; never upload raw secret-bearing files.
Screenshots need the same review. Reference restricted evidence by a safe ID,
not an access token or sensitive URL. Evidence records may be kept private;
never commit actual logs or artifacts without maintainer review and permission.
