# Phase 9 execution coordination report

**Decision: RELEASE BLOCKED.** As of 2026-12-09 UTC no external build, device,
signing, target-power-loss or remote CI result was submitted. This phase
prepared role-based tasks and intake tooling; no person has accepted an
assignment, no external party was contacted, and no external test ran.

## Execution board and responsibility

[PHASE9_EXECUTION_BOARD.md](PHASE9_EXECUTION_BOARD.md) is the operational
control document. It distinguishes gate status from workflow state and has
packets for Android build, Android networking, signing, GNOME, Hyprland,
installer storage, CI and branch protection. The Android release engineer,
Android engineer, authorized key custodian, Linux desktop engineer, Linux
release engineer, repository maintainer and repository administrator are
**roles only**, pending named assignment. The board records their respective
approval authorities and dependencies. Software QA lead reviews Python and
security QA reviews JVM; release authority makes the final decision.

## Prerequisites, evidence and dependencies

- Android: approved candidate, JDK 17, official Gradle 8.11.1, SDK 36,
  build-tools 36.0.0, accepted licenses, official network access; actual build,
  lint and device networking logs remain missing. Device cases also require
  approved controlled DNS/TCP/TLS fault fixtures.
- Signing: approved production identity and independently recorded certificate
  fingerprint, secure artifact channel and a real release APK remain missing;
  see [custodian instructions](../release-evidence/signing/SIGNING_CUSTODIAN_INSTRUCTIONS.md).
- GNOME and Hyprland: authorized physical systems, phone and safe fault
  injection remain missing; physical records and independent QA approval are
  required. Local fencing does not cancel submitted Mutter requests.
- Installer: representative disposable target storage and separately authorized
  power-fault environment remain missing. SIGKILL is not a power-cut test.
- CI: explicit commit/push authorization and actual successful run URLs and
  contexts are missing. Protection: administrator access, real contexts and
  separately authorized settings changes/verification are missing.

Previously available evidence remains unchanged: Phase 8 captured 49 passing
Python tests and partial JVM/installer checks in local logs; these do not prove
external integration. [The Phase 8 audit](../release-evidence/summaries/PHASE8_AUDIT.md)
is the actual audit path; the requested `docs/PHASE8_EVIDENCE_AUDIT.md` does
not exist. [The Phase 9 intake index](../release-evidence/PHASE9_INTAKE_INDEX.md)
distinguishes existing local outputs from future submissions. The new read-only
`release-evidence/intake.py` hashes a sanitized file and reports missing metadata
without automatically certifying it. A hash is not proof of authenticity.

## Human approvals and next actions

1. Release lead assigns named owners through an approved channel, and agrees on
   a complete candidate manifest including dirty-tree changes and intended
   untracked files. No person was assigned or contacted in this phase.
2. Android engineer provisions the approved environment and executes packets A
   and B; key custodian executes packet C privately and supplies independent
   signature evidence to the security/release authority.
3. Linux engineers execute packets D–F on authorized disposable or physical
   environments and supply per-case records to QA and release engineering.
4. Repository maintainer reviews all changes, obtains explicit publication
   authorization and runs packet G; administrator, with separate authorization,
   executes packet H after actual contexts exist.
5. Reviewers validate original output, candidate identity and limitations;
   release authority receives all signed gate evidence and residual risks.
   Approval to release is not automatic authorization to publish or deploy.

## Git integrity

At start: branch `arena/efda0bbc-tandem`, HEAD
`497c95e09d26785134b2e3b017b500e394748c24`; 14 tracked modifications,
38 non-ignored untracked files and nothing staged. Tracked diff: 909 insertions,
229 deletions. All 37 frozen baseline hashes and all 15 Phase 8 index hashes
matched. Existing untracked and tracked files were preserved. No local
regression was repeated because no relevant source changed.

New Phase 9 files (all untracked):

- `docs/PHASE9_EXECUTION_BOARD.md`
- `docs/PHASE9_EXECUTION_REPORT.md`
- `release-evidence/PHASE9_INTAKE_INDEX.md`
- `release-evidence/intake.py`
- `release-evidence/signing/SIGNING_CUSTODIAN_INSTRUCTIONS.md`

No existing tracked files were changed during this phase; no stage, commit,
push, publication, deployment or remote setting modification occurred.
