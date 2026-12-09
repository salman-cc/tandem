# Phase 9 intake index and verification workflow

**No external evidence has been submitted at 2026-12-09 06:23 UTC.** The
records below are existing local audit material, not Android, signing, physical
hardware, target power-loss, or remote CI evidence. Historical broader intake
is indexed in [PHASE8_INDEX.md](PHASE8_INDEX.md); the frozen source hashes are
in [BASELINE.md](BASELINE.md). Hashes identify bytes, not authenticity, source
provenance or test success. Human review and approval are still required.

| Evidence ID | File / type | SHA-256 | Gate | Source commit / candidate | Execution timestamp | Responsible role | Verification result |
|---|---|---|---|---|---|---|---|
| P8-LOCAL-01 | `summaries/phase8-local-regression.txt` / raw local command output copy | `41954def8b1d1055269be1bd44fe8ae3a2fdbffa65b075d1428bbb49c58448c2` | PY, JVM, INSTALL | `497c95e09d26785134b2e3b017b500e394748c24` + dirty worktree; frozen baseline | 2026-12-09 06:19:53–06:20:11 UTC | Auditing agent | Local output observed; independent human review pending. Not Android/physical/power-loss evidence. |
| P8-ENV-01 | `summaries/phase8-environment-ci.txt` / raw local command output copy | `91c06fc6e1ea2fba39ace3c4139318627b2f1d1d7ce11a311fa88b1ffa283aab` | environment, CI, PROTECT | Same HEAD + dirty worktree | 2026-12-09 06:20:21 UTC | Auditing agent | Read-only observation; API 403; no CI execution verified. |
| P8-AUDIT-01 | `summaries/PHASE8_AUDIT.md` / manual audit summary | `6623776dc73a9c0a2175112614d24e3f7ed13263cf5a483020aebbe664e43ff5` | all gates | Same HEAD + dirty worktree | 2026-12-09 UTC (audit) | Auditing agent | Secondary analysis, not raw operator output or human sign-off. |

The `.txt` logs are byte-identical copies of local `.log` captures, which are
ignored by the repository's `*.log` rule. Originals were not removed. Do not
mistake these duplicates for independent corroboration. Store sensitive raw
external logs and APKs through an approved access-controlled channel, never
keystores, passwords, tokens, pairing keys or identifying device data in Git.

## Intake without overwriting original evidence

1. Receive the original through an approved secure channel. Record its source,
   original hash, gate, commit and complete dirty-tree/candidate manifest,
   environment, UTC date/time, operator, exact procedure, exit status, raw
   output reference and reviewer. A hash alone does not authenticate any claim.
   Preserve originals unchanged; after secret/privacy review, copy only approved
   sanitized evidence into a uniquely named file. Keep sensitive artifacts
   outside Git; use their approved restricted reference and hash in a separate
   record instead of copying them into the repository.
2. For a non-sensitive file inside this repository the small read-only tool
   `python3 release-evidence/intake.py --help` computes a SHA-256 and emits a
   JSON record on stdout. Provide all metadata flags shown in help, including
   `--evidence-id`, `--gate`, `--source-commit`, `--candidate-identity`,
   `--executed-at`, `--operator`, `--environment`, `--procedure`,
   `--exit-status`, and `--reviewer`. Use a safe reviewer role if not yet
   assigned; mark the reviewer sign-off **pending** in the separate review. No
   sensitive values should be passed in arguments. A missing field is marked
   INCOMPLETE; a filled record is AWAITING REVIEW, never automatically verified.
   To save output to a new file without overwriting, in bash use
   `set -o noclobber`, then redirect to a uniquely named path; choose that path
   before execution, and do not overwrite earlier records. Check for errors.
3. Add a new row to a **new dated index** or an approved append-only intake
   record, not by modifying original logs or frozen Phase 8 index. Include ID,
   path/restricted reference, hash, gate, source commit, full candidate identity,
   execution date/timezone, operator, environment, procedure, exit status,
   actual result, limitations, reviewer and approval. Record hash of the
   sanitized file separately from the raw original if redaction changed bytes.
4. Independently compare hashes to the operator's original, candidate manifest
   and artifact, inspect raw execution output/reports, check versions and exit
   codes and reproduce critical checks where authorized. Confirm timestamps,
   source identity, test coverage and operator provenance. Record missing or
   mismatched details; a reviewer records a signed decision separately.

Intake states have precise meanings: **SUBMITTED** (received but not checked),
**INCOMPLETE** (required information missing), **AWAITING REVIEW** (complete
metadata, not yet reviewed), **TECHNICALLY VERIFIED** (reviewer has verified
the actual behavior and candidate; approval may still be pending), or
**REJECTED** (document reason; preserve original). The tool cannot determine
whether an artifact is raw, genuine, safe to publish, relevant, passing, signed
or independently reviewed. Only the authorized reviewer may set the last two
states, with an evidence-backed rationale. Update the execution board gate only
after its acceptance criteria and approval are satisfied.
