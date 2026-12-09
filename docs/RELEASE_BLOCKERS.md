# Phase 4 release blocker tracker

Decision: **RELEASE BLOCKED**. Baseline captured 2026-12-09 05:48 UTC on
branch `arena/efda0bbc-tandem` at `497c95e`; all prior phase changes were
uncommitted and have been preserved. Owners below are responsible roles, not
assignments to named individuals.

| Gate | Status | Owner | Evidence and next action |
|---|---|---|---|
| Python regression | VERIFIED locally | Linux maintainer | Run `python3 -m unittest discover -s tests -v`; see phase 4 execution record below. |
| JVM security and queue | PARTIALLY VERIFIED | Android engineer | JDK loopback TLS, proof vectors, DNS and queue harness; Android-specific provider and app remain untested. |
| Android compilation, lint, packaging | BLOCKED | Android build engineer | No SDK or build tools; wrapper cache contains only a zero-byte partial download. Install SDK 36/build-tools 36.0.0 in an authorized networked environment; run commands in `VALIDATION.md`. |
| Android networking | BLOCKED | Android engineer | JVM pin/DNS tests are not Android endpoint-fallback tests. Run endpoint, cancellation and TLS tests on the SDK/emulator or physical device. |
| Production signing | BLOCKED | Release-key custodian | Designated keystore is absent here; no configured release credentials or independently supplied fingerprint. Build with the authorized key and independently compare the `apksigner` certificate digest. Do not share secrets. |
| GNOME | BLOCKED | GNOME hardware tester | No Wayland session or Mutter device. Follow `HARDWARE_VALIDATION.md`; remote calls already submitted can complete after local quarantine. |
| Hyprland/uinput | BLOCKED | Hyprland hardware tester | `/dev/uinput` and compositor absent. Follow `HARDWARE_VALIDATION.md`. |
| Installer durability | PARTIALLY VERIFIED | Linux maintainer | ext4 SIGKILL/recovery tests and real ext4-to-tmpfs `EXDEV` test; a process kill or tmpfs test is not power-loss evidence. Test actual target filesystems and storage. |
| GitHub Actions | BLOCKED | Repository maintainer | No remote run exists for this unpushed workflow. Once authorized changes are pushed, inspect an actual PR workflow and record its URL, job results and actual check contexts. |
| Branch protection | BLOCKED | Repository administrator | `main` protection read returned HTTP 403. After checks run, inspect and configure required checks; do not assume configured job labels are observed contexts. |

## Independent audit

A deterministic test exposed a GNOME reset race between local UP bookkeeping
and queueing the D-Bus operation. Prior to the fix it incorrectly considered
the surface idle; a pending-UP reservation now forces quarantine and the
regression test passes. This does not cancel any already-submitted operation.
The installer rename function was invoked on disposable ext4 and tmpfs paths:
it returned `EXDEV`, left the source intact and did not create a destination.
The release archive checksum reported by Gradle's GitHub release matches the
wrapper configuration, but no distribution archive was downloadable here, so
its bytes were not independently hashed.

## Phase 4 execution record

At 2026-12-09 05:50:58–05:51:14 UTC, Linux 6.1.158+ with ext4 `/tmp`
and tmpfs `/dev/shm`:

- `python3 -m unittest discover -s tests -v`: **49 passed**. The first
  focused run of the new UP/reset test failed before the fix; it passed after.
- `python3 -m compileall -q linux tests`, shell `bash -n` checks, and
  `git diff --check`: passed.
- `tests/run_jvm_checks.sh` with JDK 17.0.9 and Kotlin 2.0.21: JDK TLS,
  shared proofs, 96,000 queue operations, and bounded DNS checks passed.
  Android APIs were compile-only stubs.
- Both workflow files parsed with PyYAML; push and pull-request triggers in
  `verify.yml` were present. This is not a remote execution.
- GitHub release metadata confirmed that the configured Gradle checksum
  matches the publisher's 8.11.1 bin checksum. No archive was available to
  verify locally; the prior wrapper attempt failed during download. Android SDK,
  build tools, `adb`, `apksigner`, the designated keystore and its independent
  release fingerprint were unavailable.
- The `/dev/uinput` device, Wayland environment, GNOME and Hyprland binaries
  were absent. No physical desktop procedure was run.
- The GitHub repository is `salman-cc/tandem`, default branch `main`.
  Workflow and run lists were empty and reading main branch protection
  returned HTTP 403. No workflow was triggered or settings changed.

The exact local commands and required external commands are in
`VALIDATION.md` and `HARDWARE_VALIDATION.md`. Do not interpret the recorded
JVM or mocked D-Bus outcomes as an Android build or physical integration pass.
