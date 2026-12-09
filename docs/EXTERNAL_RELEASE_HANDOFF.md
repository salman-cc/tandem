# External release validation and certification handoff

**Decision: RELEASE BLOCKED.** This is an execution plan, not a record of
successful external testing. It does not authorize a commit, push, workflow
dispatch, deployment, repository-setting change, destructive desktop operation,
or power-cut experiment. Obtain explicit authorization for each such action.

## Candidate identity, dashboard and evidence

The phase 7 pre-handoff worktree is captured in
[`release-evidence/BASELINE.md`](../release-evidence/BASELINE.md): branch
`arena/efda0bbc-tandem`, HEAD `497c95e09d26785134b2e3b017b500e394748c24`,
14 tracked modifications and 23 pre-existing untracked files. **HEAD alone is
not the candidate**. Agree on and securely transfer a complete reviewed
snapshot, including selected untracked files, or publish only after explicit
authorization. Compare content hashes, document any differences and give the
same candidate identity to all operators; do not upload secrets. If any change
is made during validation, identify it and rerun affected gates.

Copy the pending [evidence template](../release-evidence/RECORD_TEMPLATE.md)
for each case and follow the [evidence policy](../release-evidence/README.md).
Keep raw logs private, redact before sharing, and record each actual exit code.
An operator and an independent reviewer sign each record. References below are
relative to the repository root unless otherwise stated.

| Gate | Status | Current evidence and limitation | Responsible role / next action |
|---|---|---|---|
| Python | VERIFIED locally | 49 passed, phase 6; rerun when relevant changes occur | Software QA / regression on candidate |
| JVM security | PARTIALLY VERIFIED | JDK loopback, vectors, DNS and queue; Android API stubs | Security QA / Android integration |
| Android build and lint | BLOCKED | No Gradle archive or SDK in sandbox | Android engineer / build and lint |
| Android networking | BLOCKED | JVM-only evidence; no complete Android integration suite | Android engineer / actual device or emulator cases |
| Production signing | BLOCKED | No authorized key, APK or independent fingerprint | Key custodian / verify actual certificate |
| GNOME | BLOCKED | D-Bus mocks only | Linux desktop engineer / physical recovery |
| Hyprland | BLOCKED | uinput mocks only | Linux desktop engineer / physical mapping and recovery |
| Installer | PARTIALLY VERIFIED | ext4 process kills and EXDEV; no power cut | Linux release engineer / target storage |
| GitHub CI | BLOCKED | YAML parsing only, no remote run | Maintainer / authorized publication and run |
| Branch protection | BLOCKED | API 403 | Administrator / verify observed required checks |

Existing detailed references: [VALIDATION.md](VALIDATION.md),
[HARDWARE_VALIDATION.md](HARDWARE_VALIDATION.md), [RELEASING.md](RELEASING.md),
[RELEASE_GATE.md](RELEASE_GATE.md), and [PHASE6_RELEASE_GATE.md](PHASE6_RELEASE_GATE.md).
Earlier historical hardware claims in release documentation do not certify this
uncommitted candidate.

## Workstream 1 — Android build, networking and release signing

**Owners:** Android build/network engineer and authorized release-key custodian;
independent Android/security reviewer. **Dependencies:** reviewed candidate;
a private build machine with JDK 17, official SDK command-line tools, platform
36, build-tools 36.0.0, platform-tools (`adb`), accepted Android licenses,
network access to official Gradle and Google Maven, and an authorized emulator
or phone. Project configuration pins Gradle 8.11.1, AGP 8.9.1, Kotlin 2.0.21,
compile/target SDK 36, min SDK 26. Use only the bundled wrapper.

### Preflight and secure Gradle recovery

On the candidate machine, with `ANDROID_HOME` set to the approved SDK path and
`JAVA_HOME` to JDK 17, run (save output privately; redact identifying data):

```bash
cd /path/to/reviewed/tandem
java -version
"$JAVA_HOME/bin/java" -version
printf 'SDK path set: %s\n' "${ANDROID_HOME:+yes}"
test -x android/gradlew && test -f android/gradle/wrapper/gradle-wrapper.jar
cat android/gradle/wrapper/gradle-wrapper.properties
"$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" --version
"$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" --list_installed
"$ANDROID_HOME/platform-tools/adb" version
"$ANDROID_HOME/build-tools/36.0.0/apksigner" version
test -f "$ANDROID_HOME/platforms/android-36/android.jar"
test -x "$ANDROID_HOME/build-tools/36.0.0/apksigner"
```

Missing component: install the official Android command-line tools from the
Android developer site into a user-owned SDK directory and follow the SDK
license prompts. Set `ANDROID_HOME` and use:

```bash
"$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" --licenses
"$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" 'platform-tools' 'platforms;android-36' 'build-tools;36.0.0'
"$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" --list_installed
```

An authorized human must review and accept required licenses; do not bypass
them. Confirm installed packages and successful license acceptance; if a
command fails, stop and capture its real exit code. Do not modify system
packages or another user's caches.

Phase 6 observed wrapper TLS EOF and a JDK truststore mismatch with the sandbox's
system-trusted interception CA. On the new host first check DNS, secure HTTPS,
proxy policy, system/JDK trust and endpoint access. Have the organization
authenticate any enterprise CA out of band. If needed, import only that verified
CA into a **copy** of the JDK truststore using the organization's approved
procedure and point this one process at it; never disable TLS or hostname
verification. Recheck connectivity. The wrapper URL and publisher SHA-256
`f397b287023acdba1e9f6fc5ea72d22dd63669d59ed4a289a29b1a76eee151c6`
are pinned in `android/gradle/wrapper/gradle-wrapper.properties`; independently
compare with [Gradle 8.11.1 publisher metadata](https://github.com/gradle/gradle-distributions/releases/tag/v8.11.1).
The wrapper validates downloaded bytes against this checksum. For a separate
archive check download only the official binary distribution over verified HTTPS
and run `sha256sum` on it; mismatch means stop. Do not change versions or use
unofficial binaries.

### Execute build, unit tests, lint and signing checks

Use a new private empty Gradle home; never point at an existing cache. The
commands below capture each actual exit status rather than the status of `tee`.
Logs and artifacts stay private pending secret review.

```bash
cd /path/to/reviewed/tandem
umask 077
export GRADLE_USER_HOME="$(mktemp -d "${TMPDIR:-/tmp}/tandem-gradle.XXXXXXXX")"
EVIDENCE_PRIVATE="$(mktemp -d "${TMPDIR:-/tmp}/tandem-android-evidence.XXXXXXXX")"
cd android
set -o pipefail
./gradlew --version 2>&1 | tee "$EVIDENCE_PRIVATE/gradle-version.log"; rc=${PIPESTATUS[0]}; echo "gradle-version exit=$rc"
./gradlew :app:testDebugUnitTest :app:lintDebug :app:assembleDebug 2>&1 | tee "$EVIDENCE_PRIVATE/debug.log"; rc=${PIPESTATUS[0]}; echo "debug exit=$rc"
```

The debug tasks include Kotlin compilation and package a debug APK. Stop on
any nonzero status; inspect Gradle output, unit-test results under
`app/build/reports/tests/`, and lint reports under `app/build/reports/`.
Record the task outcomes, reports and exit codes. Do not claim a pass from a
cached earlier report.

In a separate shell **without any `TANDEM_*` or legacy `ASEXT_*` signing
variables**, with the empty Gradle home above and no signing configuration in
project properties or init scripts, check fail-closed behavior:

```bash
./gradlew :app:assembleRelease > "$EVIDENCE_PRIVATE/missing-signing.log" 2>&1
rc=$?; echo "missing-signing exit=$rc"
grep -F 'Release signing requires TANDEM_KEYSTORE' "$EVIDENCE_PRIVATE/missing-signing.log"
```

Expected: nonzero exit **and** the signing-specific message, not a dependency
or network failure. Inspect project and isolated Gradle configuration privately;
never print property values. If credentials cannot safely be excluded, mark
this case BLOCKED. Separately, the workflow tests an invalid *test* keystore;
that is not production identity verification.

For the real release, the custodian supplies `TANDEM_KEYSTORE`,
`TANDEM_KEYSTORE_PASSWORD`, `TANDEM_KEY_ALIAS` and optionally
`TANDEM_KEY_PASSWORD` by an approved private mechanism. See
[RELEASING.md](RELEASING.md) for the legacy `ASEXT_*` fallback. Do not enable
shell tracing or place credentials in command arguments or logs. With those
credentials available privately and **without** the debug-release opt-in:

```bash
./gradlew :app:assembleRelease > "$EVIDENCE_PRIVATE/release.log" 2>&1
rc=$?; echo "release exit=$rc"
# Only after a zero exit, verify the exact newly produced APK:
sha256sum app/build/outputs/apk/release/app-release.apk
"$ANDROID_HOME/build-tools/36.0.0/apksigner" verify --verbose --print-certs app/build/outputs/apk/release/app-release.apk
```

Do not run the final two commands if the build failed; an old APK could be
mistaken for new evidence. Capture the APK hash, verification output and compare
the certificate SHA-256 digest, normalized for separators/case, to the
**independently recorded** production fingerprint supplied by the custodian.
A missing reference, mismatch, wrong key, or verification failure blocks the
signing gate. No debug-key fallback or replacement production key is permitted;
never publish a debug-signed release. Review logs for secrets before sharing.

**Acceptance and sign-off:** real unit tests, debug and release compilation,
lint, packaging and certificate verification pass for the same candidate; report
versions, commands, logs, exit codes, APK hash, independent comparison and
reviewer approval. Failures remain blocked; fix only demonstrated failures,
record the new candidate and rerun affected gates.

### Android networking — actual device/emulator, not stubs

The existing `:app:testDebugUnitTest` covers local resolver/queue/protocol tests;
`tests/run_jvm_checks.sh` is a JVM harness with Android stubs. Neither proves
Android network integration. The repository does **not** currently provide a
complete device/instrumentation suite for the scenarios below. There is no
honest single command that runs all of them today: the Android engineer must
create an approved test-only fixture/instrumentation or use a controlled
manual lab, record its source and exact invocation, and run on Android. Do not
mark a case verified if its fault cannot be induced and observed.

Baseline installation and logs on an explicitly authorized test device:

```bash
"$ANDROID_HOME/platform-tools/adb" devices -l
"$ANDROID_HOME/platform-tools/adb" install -r app/build/outputs/apk/debug/app-debug.apk
"$ANDROID_HOME/platform-tools/adb" logcat -c
"$ANDROID_HOME/platform-tools/adb" logcat -v threadtime -s StreamSession
```

`logcat -c` clears the selected device's existing log buffer: only use it on a
disposable authorized test device; otherwise capture with a timestamp without
clearing. Stop capture with Ctrl-C and sanitize logs. Use a dedicated test
Tandem server, disposable pairing credentials, and an isolated network whose
faults are controlled by the test operator; do not disturb production DNS or
other users. `ConnectTarget` accepts QR/manual target addresses, not automatic
network discovery; candidate hosts include last-good then unique QR hosts,
bounded to 16. Record per-case fixture configuration, timestamps, expected
outcome, actual result, and resource counts before and after:

1. Pair with a test QR containing multiple candidate endpoints, one unreachable
   and one valid; observe successful fallback to the legitimate server and
   last-good behavior. Do not log or share the QR/key.
2. Use a controllable test DNS server that delays resolution beyond the client
   timeout; repeat attempts and inspect thread/executor counts. Verify retries
   remain bounded and numeric fallback works; do not assert stuck DNS calls are
   immediately terminated. If no measurable fault fixture exists, BLOCKED.
3. Use a controlled TCP blackhole and a reachable second candidate; verify
   timeout/fallback and successful TLS/proof with the valid target.
4. Use a TCP listener that accepts but does not complete TLS; verify handshake
   timeout, fallback and socket closure. Then use a different test certificate
   with the original pinned fingerprint and verify rejection, never bypass it.
5. Cancel during DNS, TCP and TLS attempts via the app's disconnect/back action;
   observe no late successful connection, socket cleanup and bounded thread
   counts after deadlines. Measure whether executors actually terminate; document
   any uninterruptible DNS workers instead of claiming termination.

Record Android version/device, server fixture, measured timing, cleanup method,
logs and pass/fail for each. The network engineer and security reviewer sign
only after observed behavior matches requirements. Missing fixture, untested
scenario or unresolved resource leak keeps this gate BLOCKED.

## Workstream 2 — GNOME and Hyprland physical validation

**Owner:** Linux desktop engineer; independent desktop reviewer. **Dependencies:**
a reviewed candidate, actual phone and isolated/authorized physical GNOME and
Hyprland Wayland sessions, functional display(s), compositor permissions and
uinput access. No privileged rules, compositor termination or fault injection
without explicit authorization. Follow full setup, commands and case details in
[HARDWARE_VALIDATION.md](HARDWARE_VALIDATION.md). Capture distribution, kernel,
compositor version, phone/Android, GPUs, displays, scale/geometry, `/dev/uinput`
permissions and sanitized daemon/device logs per case. Use screenshots only
when useful and scrub screen contents, QR codes, identifiers and pairing keys.

Run its environment commands, `gnome-shell --version` and the documented
`gdbus introspect` on GNOME; on Hyprland run `hyprctl version`,
`hyprctl monitors -j` and `hyprctl devices -j`. Record before/during/after.

- GNOME: create RemoteDesktop, verify display and mapping; exercise simultaneous
  contacts and reset pairing with active/pending input; observe quarantine.
  Test delayed D-Bus acknowledgement only with a safe, explicitly authorized
  controlled delay fixture; if unavailable mark that case BLOCKED, not passed.
  A rejected local callback **does not cancel a request submitted to Mutter**.
  In live view press `d`, wait for linked RemoteDesktop/screencast teardown,
  choose **Start Tandem**, re-pair, confirm new display, mapping, multi-touch and
  no old stuck contact. A natural timeout alone is not a controlled delay test.
- Hyprland: record input device list; initialize one uinput device and verify
  corners/centre, multiple contacts, scale and multiple monitors. On a disposable
  setup with an authorized fault method, interrupt a gesture and exercise device
  recreation; confirm compositor reattachment, new mapping, no duplicate/stuck
  devices and cleanup after stop. If no safe fault method is available, record
  BLOCKED. Compositor restart requires separate authorization.

**Acceptance:** each case has actual environment, exact steps, expected and
observed result, sanitized logs and reviewer sign-off. Mocks and mere procedure
completion are not physical verification. Failed or uninduced cases remain open.

## Workstream 3 — installer durability

**Owner:** Linux release engineer; independent storage reviewer. **Dependencies:**
reviewed candidate, representative target filesystem/storage in a completely
disposable VM or test machine, permission for any destructive storage tests,
Python 3, OpenSSL, bash, and `flock`. Never target a maintainer's working HOME,
installation, boot disk or production filesystem. The real installer may change
packages, desktop files, shell configuration and system rules: run full installs
only in an isolated disposable VM, with explicit privilege authorization.

Select a disposable mounted filesystem and record its device, filesystem,
mount options, kernel and storage characteristics. Set `TEST_ROOT` to a private
writable directory **on that filesystem**, not the working installation:

```bash
cd /path/to/reviewed/tandem
: "${TEST_ROOT:?Set TEST_ROOT to the authorized disposable target directory}"
findmnt -T "$TEST_ROOT" -o TARGET,SOURCE,FSTYPE,OPTIONS
uname -a
mkdir -p "$TEST_ROOT/tmp"
TMPDIR="$TEST_ROOT/tmp" python3 -m unittest discover -s tests -p 'test_install.py' -v
TMPDIR="$TEST_ROOT/tmp" python3 -m unittest discover -s tests -p 'test_cross_filesystem.py' -v
```

Capture separate outputs and exit codes. The harness uses temporary HOME and
mocked ancillary setup; it injects SIGKILL at journal/staging/old/new/commit/
cleanup boundaries, tests interrupted recovery, backup validation, corrupt
metadata, rollback and successful update. Check whether the EXDEV test ran or
was skipped: it requires suitable distinct filesystems including `/dev/shm`.
Do not treat a skipped case as a pass. Re-run on the target filesystem and
record that the test's temp paths are actually there.

Check direct same-directory rename and file/directory `fsync` support on that
filesystem with a **new disposable directory** (these calls succeeding do not
prove persistence after power loss):

```bash
TEST_ROOT="$TEST_ROOT" python3 - <<'PY'
import os, tempfile
with tempfile.TemporaryDirectory(dir=os.environ['TEST_ROOT'], prefix='tandem-fsync-') as d:
    old, new = os.path.join(d, 'old'), os.path.join(d, 'new')
    with open(old, 'xb') as f:
        f.write(b'tandem validation\n'); f.flush(); os.fsync(f.fileno())
    os.rename(old, new)
    fd = os.open(d, os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0))
    try: os.fsync(fd)
    finally: os.close(fd)
    assert open(new, 'rb').read() == b'tandem validation\n'
print('file fsync, same-directory rename and parent fsync returned successfully')
PY
```

In the disposable VM, use `./install.sh` from the reviewed checkout, confirm a
successful install and rerun after interruption/recovery; inspect the journal
and backup before further actions. For invalid metadata stop and preserve both
active and backup trees, as described in `VALIDATION.md`. Record install,
repeated recovery and post-recovery execution results. Full install can invoke
sudo and change system state; stop if isolation or authorization is uncertain.

Physical power interruption requires an independently approved storage test
plan, sacrificial machine/device and controlled fault equipment. Capture exact
fault timing, journal/backup state after reboot and repeated recovery; never
simulate it by calling SIGKILL and call it a power cut. Success requires the
filesystem and hardware to honor `fsync` and atomic same-filesystem rename.
Ancillary changes are not transactional. Reviewer signs each storage and fault
record; absent physical power evidence remains an explicit limitation and the
durability gate cannot claim complete power-loss verification.

## Workstream 4 — GitHub Actions and branch protection

**Owners:** repository maintainer and separately authorized repository
administrator. **Dependencies:** reviewed candidate and explicit authorization
before commit, push, PR creation, workflow dispatch or settings changes.
Read-only preflight:

```bash
git branch --show-current
git status --short
git diff --stat
git diff
git ls-files --others --exclude-standard
git remote -v
git ls-remote --heads origin arena/efda0bbc-tandem
gh auth status
gh repo view --json nameWithOwner,defaultBranchRef,viewerPermission
gh workflow list --all
gh run list --limit 20
```

Redact authentication output before sharing. As of phase 7, `pages.yml` is
tracked and can deploy Pages; `verify.yml` is untracked, declares push/PR
triggers, `contents: read` and jobs labeled Linux checks and Android checks.
Those labels are **not yet observed status contexts**. Remote workflow and run
lists were empty; main protection API returned 403 despite viewer role ADMIN.
Local YAML parsing is not CI execution.

After explicit authorization only: review complete tracked diff **and every
intended untracked file**, binaries included; screen for secrets and exclude
private signing material. Commit only approved files to the current branch and
push only that branch. Observe the triggered workflow and use `gh run list`,
`gh run view <actual-run-id> --log` to collect run URL, candidate SHA, jobs and
actual check contexts from the PR/checks UI or API. Investigate failures,
reproduce locally and record successful reruns. Do not fabricate run IDs or
check names. Do not trigger Pages or deployment without separate authorization.

After real runs and separate authorization, an administrator with actual
settings access inspects main branch protection or rulesets, configures the
**observed** required checks and verifies enforcement on an authorized test PR.
Record authoritative settings evidence, actual contexts, test PR URL and
reviewer. An API 403 is not proof protection is enabled or disabled. Failed
workflow, absent contexts or unverified protection keeps the corresponding gate
BLOCKED.

## Formal release acceptance

Use the [pending approval checklist](../release-evidence/summaries/ACCEPTANCE_TEMPLATE.md)
for separate software, Android build, key custodian, Linux desktop, installer,
CI/CD and release administrator sign-offs. Each must cite actual evidence for
the **same candidate** and document limitations and independent review. The
release administrator may approve only after all mandatory security, signing
and integration gates are actually verified and residual risks dispositioned.
Approval to release is distinct from authorization to commit, publish or deploy.
