# Zero-fault engineering tracker

Initial state: branch `arena/efda0bbc-tandem`, commit `497c95e09d26785134b2e3b017b500e394748c24`, clean worktree. Linux owns capture, authentication and touch injection; Android is the TLS/proof client and decoder. Both share protocol v2 framing and proof semantics; no wire-format change was made.

| Workstream | Status | Root cause, implementation, tests and remaining risk |
|---|---|---|
| Pairing revocation | TESTING | Handshake and admission raced file rotation. Added generation validation and a cross-process file lock; deterministic authenticated interleaving and TLS tests pass. Hardware/end-to-end TUI reset still untested. External tools modifying the key without the lock are detected by polling, not serialized. |
| Decode queue | BLOCKED | Queue and counter were separately synchronized. Added a monitor-protected bounded queue and stress/boundary tests. JVM stress harness now passes with a provisioned JDK; Android SDK tests remain blocked. |
| Protocol tests and CI | TESTING | Added real Python TLS/proof tests, shared vectors, Android framing/proof tests and PR workflow. Python tests pass; Android tests and CI execution remain unverified. Certificate mismatch on Android, connection-attempt integration and additional malformed inputs still need tests. |
| Touch recovery | TESTING | State changed before writes, whose partial success is unknown. Router resets gestures; uinput is destroyed/recreated; short writes are handled. Mock tests pass. Real uinput/compositor reattachment and GNOME asynchronous D-Bus errors need hardware verification. |
| Release signing | BLOCKED | Debug-key fallback was automatic. Added explicit opt-in and validation, plus CI certificate comparison. A JDK was provisioned in phase 2, but no Android SDK or release keystore is available; APK builds and certificate verification have not run. |
| Connection attempts | BLOCKED | TCP was parallel but TLS serial, with a thread per address. Bounded candidates/workers and parallel TLS with per-attempt watchdog. JVM resolver stress passes; Android endpoint/fallback tests have not run. Uninterruptible DNS calls may outlive an attempt but now consume a bounded process-wide pool. |
| Installer | TESTING | Old tree was deleted before copy and all download errors fell back to main. Added archive validation, staging, backup and rollback; mocked download, archive, extraction, replacement and rollback tests pass. SIGKILL recovery is automated in phase 2; full distro and power-loss testing remain outstanding. |
| Reproducible builds and docs | TESTING | Wrapper checksum absent; pinned to Gradle's 8.11.1 release checksum, documented commands and signing. Python and shell syntax checks pass; Android build and published release verification remain untested. |

## Touch recovery limitation

An event write can partially reach the kernel. Recovery destroys and recreates the uinput device instead of assuming the event was not delivered; all active gestures are cancelled. If recreation fails, a later down retries it. Mutter uses asynchronous D-Bus and reports failures separately, so its actual remote state cannot be guaranteed by this synchronous recovery. Check reattachment and coordinate mapping on real Hyprland/GNOME sessions.

## Phase 2 update

| Residual area | Status | Evidence and limits |
|---|---|---|
| Android security and networking | TESTING | Process-wide bounded DNS resolver and numeric fallback added. The real JDK TLS wrapper rejects an incorrect pin; a JVM harness exercised 96,000 queue operations and uninterruptible DNS retries. Harness uses compile-only Android stubs. Android SDK build, endpoint fallback, and release signing remain BLOCKED: wrapper distribution host is inaccessible and SDK absent. |
| Revocation | TESTING | inotify plus periodic reconciliation; generation guards on sends, dispatch and queued injection. Deterministic tests cover operation/revocation serialization and external atomic key replacement. GNOME D-Bus operations already queued or sent can execute after invalidation; this remains a high-severity limitation, not a verified end-to-end revocation guarantee. |
| Desktop recovery | TESTING | uinput device state, locking, retry cooldown and bounded close wait added. Mock short writes, recovery failure and GNOME D-Bus timeout tested. No physical compositor or device test. GNOME remote contacts remain uncertain on asynchronous failure. |
| Crash-safe install | TESTING | Same-filesystem journal, flock, fsync, startup recovery and ordered commit cleanup. Six real SIGKILL boundaries and corrupt marker tested. No power-cut, filesystem fault or full distro test; ancillary setup is not transactional. |
| CI and branch protection | TESTING | YAML parsed locally; stable checks and manual protection instructions documented. No remote workflow runs; no repository settings modified. |

See [VALIDATION.md](VALIDATION.md) for the matrix, exact commands, requirements,
durability assumptions and manual desktop checks.

## Phase 3 update

The release assessment is **RELEASE BLOCKED**; see [RELEASE_GATE.md](RELEASE_GATE.md).
GNOME touch now fences queued work by epoch and quarantines uncertain state,
with bounded queued/in-flight work and a watchdog. Deterministic mock tests do
not prove remote cancellation, compositor teardown or reattachment; already
submitted requests remain uncertain and user-controlled stop/start is required.
The installer now journals staged progress, uses `os.rename` without EXDEV
copy fallback, validates active/backup trees before destructive cleanup, and
has tests interrupting recovery itself. Android SDK builds, actual signing,
physical desktop tests, remote Actions and branch protection remain unverified.

## Phase 4 update

Decision: **RELEASE BLOCKED**. The independent review reproduced a GNOME
UP/reset race, then added a pending-UP reservation and a passing deterministic
regression test. A real cross-filesystem call to the installer's rename helper
between ext4 and tmpfs returned EXDEV and preserved the source. The complete
local Python suite passed 49 tests and JVM checks passed with Android API stubs
on 2026-12-09. Android SDK build/signing, physical desktops, remote Actions,
branch protection and physical power-loss testing remain unverified. See
[RELEASE_BLOCKERS.md](RELEASE_BLOCKERS.md) and
[HARDWARE_VALIDATION.md](HARDWARE_VALIDATION.md).
