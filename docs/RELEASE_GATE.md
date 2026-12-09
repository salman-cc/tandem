# Production release gate — Phase 3

Assessment: **RELEASE BLOCKED**. A mock is not a compositor test and a JVM
harness with Android API shims is not an Android release build. No repository
protection changes or workflow dispatches were authorized.

## Baseline and regression evidence (UTC)

At 2026-12-09 05:35 UTC, branch `arena/efda0bbc-tandem` had the existing
phase 1/2 changes uncommitted. Baseline: 31 Python tests passed and the JVM
harness passed queue, DNS, proof and loopback TLS checks. No `/dev/uinput`,
Wayland display, Android SDK or `sdkmanager` was present. Repository:
`salman-cc/tandem`, default branch `main`. `gh run list` returned no runs;
reading branch protection returned HTTP 403.

| Dimension | Status | Evidence / outstanding requirement |
|---|---|---|
| Security correctness | PARTIALLY VERIFIED | Local TLS proof and pin checks; GNOME already-submitted calls can still complete after revocation. |
| Concurrency | PARTIALLY VERIFIED | Python generation tests, GNOME mock races and JVM queue stress; real compositor and Android races remain. |
| Android build and lint | BLOCKED | JDK 17 was available, but the Gradle distribution host is inaccessible and SDK 36 absent. |
| Release signing | BLOCKED | Actual release APK and production certificate have not been checked. |
| Linux input | PARTIALLY VERIFIED | Mock uinput failures and GNOME asynchronous failure tests; no kernel device. |
| Desktop integration | BLOCKED | No GNOME/Hyprland desktop or physical phone available. |
| Installer recovery | PARTIALLY VERIFIED | Actual process SIGKILL and mocked failures; no power interruption or cross-filesystem fault test. |
| CI enforcement | NOT VERIFIED | YAML parsed locally; no actual workflow run, and branch protection could not be inspected. |
| Documentation | PARTIALLY VERIFIED | Commands and limitations documented; procedures not yet field-tested. |
| Reproducibility | PARTIALLY VERIFIED | Gradle checksum pinned; complete Android build not reproduced. |

## GNOME touch failure lifecycle

Input arrives through a generation-guarded client and is routed to a slot.
The surface captures an epoch when queuing work to its GLib worker. The worker
checks the epoch while holding the state lock before submission. In-flight
requests retain their epoch and a deadline. An error, missing acknowledgement,
queue overflow or a generation reset with possible active work enters
`STATE_UNCERTAIN`, clears local contacts, notifies connected phones, fences
queued work and blocks new touches. Late acknowledgements retire bookkeeping
but cannot reactivate the surface. Closing it sets `CLOSED_LOCAL`; this does
**not** claim that Mutter has terminated the remote session. A new surface is
created only after the user stops and starts Tandem. The owned RemoteDesktop
and virtual display sessions are stopped together by `GnomeBackend.teardown`;
no unrelated desktop session is stopped automatically.

No local fence cancels a request already received by Mutter. The `CANCEL_REQUESTED`
state describes a local fence, not successful remote cancellation. An already
submitted touch may complete later; remote state is unknown until the linked
session has actually ended. Watch for teardown failures, disconnect or stop
Tandem, and do not resume touch until a successful fresh session and mapping
are confirmed. Real GNOME session teardown, reattachment and late replies have
not been observed in this sandbox. Automatic reinitialization remains blocked
because it would disrupt the display without an authorized recovery policy.

## Recovery procedures

* **GNOME remote touch uncertainty:** in the live view press `d` to disconnect;
  wait for shutdown, then choose **Start Tandem**. Confirm the virtual display
  and touch mapping. If teardown errors persist, inspect the daemon log and
  stop the affected Tandem process/session; do not terminate unrelated sessions.
* **Interrupted installer:** rerun `./install.sh` from the same checkout, or
  rerun the documented installer command. It first locks and reconciles the
  journal. If it reports invalid metadata or invalid trees, stop; preserve
  `~/.local/share/tandem/.install-transaction` (or the corresponding
  `$XDG_DATA_HOME/tandem` path) and inspect both `old` and `linux` before
  taking manual action. Never remove the backup simply to clear the error.
* **Signing failure:** verify `TANDEM_KEYSTORE`, `TANDEM_KEYSTORE_PASSWORD`,
  `TANDEM_KEY_ALIAS` and, if needed, `TANDEM_KEY_PASSWORD` privately; rebuild
  with `cd android && ./gradlew :app:assembleRelease`. Use the SDK's
  `apksigner verify --verbose --print-certs` and compare the certificate
  digest to the independently recorded release fingerprint. Do not publish an
  explicit debug-key test build. See `RELEASING.md`.
* **uinput recreation failure:** stop and restart Tandem, check `/dev/uinput`
  and seat permissions, then confirm there is one `tandem-touch` device and no
  stuck contacts. Follow the distro guidance in `PLATFORMS.md`; do not change
  privileged device rules without the user's authorization.
* **CI failure:** inspect the failing GitHub Actions job and its logs; reproduce
  with the commands in `VALIDATION.md`. Do not relax the check to make it pass.

## Physical desktop record template (NOT VERIFIED)

For both GNOME and Hyprland record OS, kernel, desktop/compositor version,
monitor geometry/scaling, `/dev/uinput` permissions and device listing, phone
and Android version, steps, expected/actual result, timestamps and logs. GNOME:
exercise RemoteDesktop setup, reset during multiple contacts, D-Bus timeout,
teardown, restart, mapping and display changes. Hyprland: exercise device
recreation, discovery, permissions, scaling, multi-monitor mapping and
compositor restart. Verify no duplicate devices, stuck slots, ghost contacts or
unexpected pointer movement. No physical environment was available here.

## Administrator-only CI setup

After a real workflow run reports its check names, a repository administrator
should configure `main` branch protection or a ruleset to require **Linux
checks** and **Android checks** on pull requests. Confirm both appear on a test
PR. The Linux job covers Python, security and installer regressions; Android
covers protocol tests, build, lint and signing checks. These names are
configured job names, not observed GitHub status contexts yet. Remote settings
were not changed or verified; read access returned 403.

## Phase 3 execution record

At 2026-12-09 05:41:42–05:41:58 UTC on Linux kernel 6.1.158+ and an
ext4-backed workspace, `python3 -m unittest discover -s tests -v` passed
47 tests; this includes simulated D-Bus replies, generation races and
SIGKILL installer recovery. `python3 -m compileall -q linux tests`, the shell
syntax checks and `git diff --check` passed. Both workflow YAML files parsed;
this is syntax validation only, not a GitHub Actions execution. The pure-JVM
harness passed shared proof/pinning, JDK loopback TLS, 96,000 queue operations
and bounded DNS retries using JDK 17.0.9 and Kotlin 2.0.21. Full output was
collected during the run; rerun the commands in `VALIDATION.md` to reproduce.
The Gradle wrapper attempt failed during download with a TLS EOF from the
restricted distribution host. No Android SDK, emulator, physical phone,
Wayland session or `/dev/uinput` was available.

Android configuration: Gradle 8.11.1, Android Gradle Plugin 8.9.1, Kotlin
plugin 2.0.21, JDK 17, compile/target SDK 36, minimum SDK 26. Physical-device
and emulator behavior, dependency resolution, actual release packaging,
invalid-credential behavior and APK certificate remain unverified.
