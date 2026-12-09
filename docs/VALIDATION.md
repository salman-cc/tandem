# Residual-risk validation

## Verification matrix

| Component | Environment / evidence | Status |
|---|---|---|
| Python daemon and protocol | `python3 -m unittest discover -s tests -v`; real local TLS, generation races and inotify | PARTIALLY VERIFIED — not a full desktop session |
| Protocol and pinning | `tests/run_jvm_checks.sh`; JDK loopback TLS and shared Kotlin/Python proof vectors; Android-only APIs are compile-time stubs | PARTIALLY VERIFIED — not Android TLS implementation |
| Android networking | Process-wide bounded DNS and JDK resolver stress | PARTIALLY VERIFIED — Android endpoint fallback/cancellation not run |
| Decode queue | JVM harness: 96,000 concurrent operations, byte invariant and 16 MiB boundary | PARTIALLY VERIFIED — Android MediaCodec integration not run |
| Release signing | Gradle validation and CI signing checks exist | BLOCKED — Gradle distribution and SDK unavailable here |
| Touch injection | Mock failed writes, device recreation, GNOME epoch fencing, late acknowledgements and D-Bus timeout | PARTIALLY VERIFIED — no real uinput or Mutter session |
| Installer | Actual SIGKILL at six transaction boundaries and interrupted recovery on ext4; actual `EXDEV` between ext4 and tmpfs | PARTIALLY VERIFIED — no physical power-cut testing |
| CI/CD | YAML parsed and local Linux/JVM checks executed; GitHub run list returned no runs | NOT VERIFIED — unpushed workflow has never run |

## Commands and requirements

Linux Python 3 and OpenSSL:

```sh
python3 -m unittest discover -s tests -v
python3 -m compileall -q linux tests
bash -n install.sh tests/run_jvm_checks.sh linux/tandem linux/start-tandem.sh linux/python.sh
```

Pure JVM checks require JDK 17 and Kotlin compiler 2.0.21 on `PATH`:

```sh
./tests/run_jvm_checks.sh
```

The harness uses compile-only Android `Base64` and `JSONObject` stubs, which
throw if called. It tests real JDK TLS and the production trust manager, not
Android's TLS provider or the full Android application. `tls-test.p12` contains
an intentionally public test-only key and password; never use it for releases.

Full Android validation requires JDK 17, Android SDK platform 36 and build-tools
36.0.0, plus access to the Gradle 8.11.1 distribution and Google Maven:

```sh
cd android
sdkmanager 'platforms;android-36' 'build-tools;36.0.0'
./gradlew :app:testDebugUnitTest :app:lintDebug :app:assembleDebug
# Must fail without release credentials:
./gradlew :app:assembleRelease
# Only for local testing, with no release credentials configured:
./gradlew :app:assembleRelease -Ptandem.allowDebugRelease=true
"$ANDROID_HOME/build-tools/36.0.0/apksigner" verify --print-certs app/build/outputs/apk/release/app-release.apk
```

For an actual release, configure the private keystore and verify the displayed
certificate fingerprint against an independently stored value as described in
[RELEASING.md](RELEASING.md). CI also tries an invalid test-keystore password.
Never print or commit actual signing secrets.

## Transaction recovery and durability

The installer serializes runs with `flock`. It stages in the destination
filesystem, fsyncs staged files and directories, moves the old tree into the
journal, activates the new tree, and fsyncs both rename directories. Python
`os.rename` fails on cross-filesystem moves rather than copying and deleting.
The durable journal records schema, stage, fixed tree names, validation and
activation state, pending cleanup, and the SHA-256 identity of the staged
`tandemd.py` (not a release version). Journal progress is diagnostic; recovery
uses the actual fixed paths and the durable commit marker, because a crash can
occur between a rename and the next journal update. Corrupt metadata fails
closed. Before restoring a backup or deleting it after commit, recovery checks
required files and Python syntax; that check cannot prove functional health. An
uncommitted journal restores the old tree on the next run. After a durable
commit marker, recovery completes backup cleanup instead. A malformed marker
fails closed for manual inspection. If no previous tree existed, recovery may
retain the validated new tree.

The cross-filesystem test invokes the actual installer rename function between
disposable ext4 and tmpfs paths and verifies `EXDEV` without copying or
deleting the source. The SIGKILL and cross-filesystem tests do not simulate
lost writes or a real power cut. Durability
still depends on the filesystem and storage honoring `fsync` and atomic
same-filesystem directory rename. A crash between renames can leave the
command temporarily unavailable until the installer is rerun. Ancillary
system packages, desktop files and shell configuration are not transactional.

## Touch recovery and real-device checklist

The uinput state machine is `READY → RECOVERING → READY` or `UNAVAILABLE`
(one-second retry cooldown); shutdown enters `CLOSED`. Recovery destroys and
closes the old device before recreating it and cancels all active gestures.
It cannot guarantee the compositor reattaches or preserves mapping.

On Hyprland, start Tandem, drag and multi-touch, simulate a device failure,
then confirm all contacts lift, a single new `tandem-touch` device appears,
and new touches land on the virtual monitor. On GNOME, exercise multi-touch,
RemoteDesktop timeout/disconnect and session restart while checking logs and
for stuck contacts. These checks have **not** run here. GNOME sends D-Bus
asynchronously. Local queued operations are fenced by surface epoch; if
contacts, queued work or unacknowledged calls exist on revocation, touch is
quarantined. Timeout, disconnection and a missing callback also quarantine it.
Stale acknowledgements cannot resume input. A request already sent to Mutter
can still complete after revocation, and remote contact state may be uncertain.
The app does not silently terminate or recreate the linked display session:
stop Tandem from its live view with `d`, wait for teardown, and start it again.
This cancels active gestures and interrupts the virtual display. Verify the
recreated session and mapping on hardware before resuming. A local timeout or
cancellation is not proof of remote cancellation.

## Required checks and branch protection

The `Verify` workflow runs on pushes and pull requests with `contents: read`.
Its stable job names are **Linux checks** and **Android checks**. No repository
settings were modified. After the workflow has actually run on GitHub, a
repository administrator can open **Settings → Branches → Branch protection
rules**, edit the rule for `main`, enable **Require status checks to pass before
merging**, and select those two check names. Alternatively configure an
equivalent repository ruleset. Verify the selected checks appear on a test PR;
check names cannot be selected reliably before GitHub has seen them run.
The website deploy workflow uses separate Pages permissions and is not a code
verification check.

For a structured physical test procedure and evidence template see
[HARDWARE_VALIDATION.md](HARDWARE_VALIDATION.md). The current release blockers,
owning roles and most recent execution record are in
[RELEASE_BLOCKERS.md](RELEASE_BLOCKERS.md).
