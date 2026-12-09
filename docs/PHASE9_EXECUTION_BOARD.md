# Phase 9 — release blocker execution board

**Decision: RELEASE BLOCKED.** Operational control for human execution; no one
has been assigned by name and no external test is claimed. The current candidate
is a dirty worktree on `arena/efda0bbc-tandem`, HEAD `497c95e09d26785134b2e3b017b500e394748c24`;
HEAD alone does not identify it. Agree on an approved complete candidate
snapshot, compare the [baseline](../release-evidence/BASELINE.md) hashes and
record a candidate manifest for each environment. Review all files before any
publication. Do not use a different candidate silently.

**No authorization is granted to commit, push, deploy, dispatch a workflow,
change repository settings, terminate a desktop session, accept SDK licenses on
someone else's behalf, or perform destructive/power-interruption tests.**
Detailed runbooks: [external handoff](EXTERNAL_RELEASE_HANDOFF.md),
[validation](VALIDATION.md), [hardware](HARDWARE_VALIDATION.md),
[releasing](RELEASING.md). Evidence procedure: [intake index](../release-evidence/PHASE9_INTAKE_INDEX.md).

## Live control dashboard

Execution workflow and gate status are separate. Workflow states: **WAITING
FOR ASSIGNED ENGINEER**, **ENVIRONMENT NOT PROVISIONED**, **EXECUTION IN
PROGRESS**, **EVIDENCE SUBMITTED**, **AWAITING INDEPENDENT REVIEW**,
**VERIFIED**, **BLOCKED**. The state names are available for future updates;
no item is in progress or submitted merely because this board exists. Gate
statuses: VERIFIED, PARTIALLY VERIFIED, BLOCKED, NOT VERIFIED. Roles are
unassigned, not asserted to have accepted work. All entries below await an
assigned engineer; the listed reason is the present operational blocker.

| ID / severity | Gate status | Workflow state / reason | Owner role | Final approval | Dependency / next action |
|---|---|---|---|---|---|
| PY / standard | VERIFIED locally | AWAITING INDEPENDENT REVIEW | Software QA | QA lead | Review phase 8 local 49-test output and candidate identity; rerun only if relevant changes. |
| JVM / high | PARTIALLY VERIFIED | AWAITING INDEPENDENT REVIEW | Security QA | Security QA | Review local JDK harness and limitations; Android integration remains separate. |
| AND-BUILD / high | BLOCKED | ENVIRONMENT NOT PROVISIONED | Android release engineer | Release engineering lead; Android release engineer sign-off | Candidate, approved SDK/network and release packaging; execute packet A. |
| AND-NET / high | BLOCKED | ENVIRONMENT NOT PROVISIONED | Android engineer | QA lead; Android QA sign-off | AND-BUILD debug APK, authorized device and controlled network fixture; packet B. |
| SIGN / critical | BLOCKED | BLOCKED — authorized identity and fingerprint unavailable | Authorized key custodian | Security/release authority and key custodian | AND-BUILD environment, approved keystore and independently recorded fingerprint; packet C. |
| GNOME / high | BLOCKED | ENVIRONMENT NOT PROVISIONED | Linux desktop engineer | QA lead; Linux QA sign-off | Candidate, phone and physical GNOME; packet D. |
| HYPR / high | BLOCKED | ENVIRONMENT NOT PROVISIONED | Linux desktop engineer | QA lead; Linux QA sign-off | Candidate, phone and physical Hyprland/uinput; packet E. |
| INSTALL / high | PARTIALLY VERIFIED | ENVIRONMENT NOT PROVISIONED | Linux release engineer | Release engineering lead; Linux release engineer sign-off | Disposable representative storage and separately authorized power fault; packet F. |
| CI / high | BLOCKED | BLOCKED — publication not authorized | Repository maintainer | Engineering lead; repository maintainer sign-off | Approved candidate, explicit commit/push authorization; packet G. |
| PROTECT / high | BLOCKED | BLOCKED — access and observed CI contexts unavailable | Repository administrator | Repository owner; administrator sign-off | Real CI contexts, authorized admin access and separate settings authorization; packet H. |

Approval authorities listed above are distinct from named operators and from
the final release authority. No gate or release completion percentage follows
from a document, template, hash, or attempted test.

## Packet A — Android build and lint (AND-BUILD)

**Owner:** Android release engineer. **Environment/access:** authorized build
machine with JDK 17, official Gradle wrapper 8.11.1 (checksum-pinned), Android
Gradle Plugin 8.9.1, Kotlin 2.0.21, SDK platform 36, build-tools 36.0.0,
minimum SDK 26, official SDK tools, `adb`, `apksigner`, accepted licenses and
network access to Gradle/Google Maven. **Prerequisites/dependencies:** reviewed
candidate and approved secure environment; release packaging also depends on
SIGN/custodian access. **Severity/status:** high / BLOCKED; completion pending.

**Execution:** follow exact preflight, isolated `GRADLE_USER_HOME`, secure TLS
and checksum procedure in [handoff workstream 1](EXTERNAL_RELEASE_HANDOFF.md#workstream-1--android-build-networking-and-release-signing)
and [VALIDATION.md](VALIDATION.md#commands-and-requirements). In `android/`,
run `./gradlew :app:testDebugUnitTest :app:lintDebug :app:assembleDebug` and,
after credentials are supplied privately, `./gradlew :app:assembleRelease`.
The release command must use the approved signing identity, without debug
fallback. Capture each actual exit code; stop after a failure. Do not disable TLS,
bypass licensing or reuse an unidentified old APK. The Kotlin compile happens
as part of the actual Gradle build; do not invent task names.

**Deliverables:** sanitized environment/SDK list, license confirmation, wrapper
version and archive integrity evidence, complete private logs and exit codes,
unit/lint reports, release packaging output and SHA-256 of the new APK. **Pass:**
all required tasks exit zero, reports pass and artifact identity matches this
candidate; independent reviewer checks logs. **Approval:** Android release
engineer then release engineering lead. Failures go back to owner with logs;
no completion without real execution.

## Packet B — Android networking (AND-NET)

**Owner:** Android engineer. **Access/environment:** authorized emulator or
phone, candidate debug APK, dedicated test server and isolated fault-controlled
DNS/TCP/TLS network; approval to exercise that test environment. **Depends on:**
AND-BUILD and controlled test fixtures. **Severity/status:** high / BLOCKED.

**Execution:** follow the actual device install and per-case procedure in
[handoff Android networking](EXTERNAL_RELEASE_HANDOFF.md#android-networking--actual-deviceemulator-not-stubs).
Exercise multiple candidate endpoints; delayed DNS and bounded retries; TCP
fallback; TLS handshake timeout and pin mismatch; cancellation; socket cleanup;
executor termination; and successful connection after an earlier candidate
stalls. Measure before/after resources and eventual behavior. No existing
single device test suite covers all cases: the engineer must supply an approved
test-only fixture or controlled manual method and exact invocation. If a fault
cannot be safely induced or measured, record that case BLOCKED. Stuck DNS may
outlive a local attempt; do not claim immediate termination.

**Deliverables:** device/Android and server versions, exact fixture, procedures,
per-case expected/actual, timing, resource counts, sanitized raw logs and test
exit codes. **Pass:** all cases observed on Android and independently reviewed;
JVM API stubs do not qualify. **Approval:** Android QA and QA lead.

## Packet C — production identity (SIGN)

**Owner:** authorized key custodian. **Environment/access:** private approved
build host, authorized production keystore/configuration, independently stored
production fingerprint, SDK `apksigner`, approved secure artifact channel.
**Depends on:** reviewed candidate and AND-BUILD tooling. **Severity/status:**
critical / BLOCKED. Execute [custodian instructions](../release-evidence/signing/SIGNING_CUSTODIAN_INSTRUCTIONS.md).

**Deliverables:** production APK via approved secure channel, SHA-256, verified
signature output, separate reference fingerprint comparison, artifact/source
identity and authorized approver/date. **Pass:** successful fresh release build,
verified actual signature and independently sourced exact fingerprint match;
no debug key, replacement key, credentials in evidence, or APK-only reference.
**Approval:** custodian and security/release authority. No key or password is
requested. Missing reference or keystore keeps this gate BLOCKED.

## Packet D — GNOME physical session (GNOME)

**Owner:** Linux desktop engineer. **Environment/access:** authorized physical
GNOME Wayland host, phone, RemoteDesktop/screencast access and controlled delay
fixture; no unrelated session disruption. **Depends on:** agreed candidate and
approved hardware. **Severity/status:** high / BLOCKED.

**Execution:** [physical GNOME procedure](HARDWARE_VALIDATION.md#gnome-procedure):
create RemoteDesktop; test simultaneous contacts; reset pairing with active
input; verify quarantine; safely induce and observe delayed acknowledgement. If
delay cannot be induced safely, that case is BLOCKED. After quarantine press
`d` to stop the linked Tandem session, wait for termination, start Tandem again,
re-pair, confirm new RemoteDesktop/display, touch mapping and no stale contacts.
Local callback rejection cannot cancel a D-Bus request already sent to Mutter.

**Deliverables:** OS/kernel, GNOME version, hardware, phone, monitors/layout and
scale, exact steps, expected/actual, sanitized logs and safe screenshots where
useful, including teardown and late-ack observation. **Pass:** all physical
cases pass with independent review; mocks do not count. **Approval:** Linux QA
and QA lead.

## Packet E — Hyprland physical input (HYPR)

**Owner:** Linux desktop engineer. **Environment/access:** authorized physical
Hyprland host, phone, `/dev/uinput` permissions, multiple monitors and safe
authorized fault method. **Depends on:** agreed candidate and approved hardware.
**Severity/status:** high / BLOCKED.

**Execution:** [physical Hyprland procedure](HARDWARE_VALIDATION.md#hyprland-procedure):
initialize uinput, inspect before/during/after `hyprctl devices -j` and
`hyprctl monitors -j`; verify corners/centre, scaling, multi-touch and
multi-monitor mapping; exercise interrupted gesture and device recreation,
compositor reattachment, duplicate detection and cleanup. If a safe fault method
is unavailable mark it BLOCKED. Compositor restart requires separate authority.

**Deliverables:** OS/kernel, Hyprland version, hardware/phone, monitor layout,
scale, exact procedure, expected/actual, sanitized logs and safe screenshots.
**Pass:** actual physical operation and recovery with no duplicate/stuck input
and correct mapping, reviewed independently. **Approval:** Linux QA and QA lead.

## Packet F — installer target storage (INSTALL)

**Owner:** Linux release engineer. **Environment/access:** disposable VM/test
machine and representative storage with approved privileged access where
necessary. Never run destructive cases on a working installation. **Depends on:**
candidate and test storage; physical power fault requires separate explicit
authorization and sacrificial equipment. **Severity/status:** high / PARTIAL.

**Execution:** follow [handoff installer workstream](EXTERNAL_RELEASE_HANDOFF.md#workstream-3--installer-durability)
and [transaction recovery](VALIDATION.md#transaction-recovery-and-durability):
record `findmnt` and mount configuration, test actual same-filesystem rename,
file and parent-directory fsync, run `test_install.py` and
`test_cross_filesystem.py` with disposable `TMPDIR` on the target, record skips,
then in an isolated VM execute installation and recovery repeatedly, observing
activation, journal, backup, rollback and post-recovery installation. Inspect
and preserve backup/journal on corruption. Power interruption needs a separately
approved controlled plan; process SIGKILL and simulated errors are not power
loss or storage-device failure tests. The installer may change packages and
system configuration, so mere HOME isolation is not sufficient.

**Deliverables:** device/filesystem/mount and controller details; commands and
exit codes; logs and expected/actual state before/after each fault; repeated
recovery and approved power-cut results or explicit missing limitation. **Pass:**
reviewed target behavior and requested fault classes demonstrated; document
filesystem/controller fsync guarantees and ancillary non-transactional changes.
**Approval:** Linux release engineer and release engineering lead.

## Packet G — GitHub Actions (CI)

**Owner:** repository maintainer. **Environment/access:** authorized access to
`salman-cc/tandem`; reviewed candidate and explicit permission for each commit,
push, PR/workflow operation. **Depends on:** approved file list and authorization.
**Severity/status:** high / BLOCKED. No publication is authorized now.

**Before authorization:** inspect `git status --short`, `git diff`,
`git ls-files --others --exclude-standard`, all 14 modified tracked files and
all current untracked files including binary fixtures; compare the frozen
baseline, review workflow permissions/triggers, secret-scan safely, confirm
branch `arena/efda0bbc-tandem` and permissions. Do not automatically stage
untracked files. After authorization, approve the precise file list; commit
only approved changes, push only the current branch, observe real workflow
runs, save URLs/revision/trigger/job results and exact observed check contexts;
inspect failures, reproduce and verify reruns. The website workflow can deploy
and requires separate authorization. **Deliverables:** review, approval, run
URLs, SHA, logs and actual contexts. **Pass:** real successful workflow on the
intended revision with reviewed failures/reruns. **Approval:** repository
maintainer and engineering lead.

## Packet H — branch protection (PROTECT)

**Owner:** repository administrator. **Environment/access:** authoritative
settings access; explicit authorization for any change. **Depends on:** real
CI run and observed contexts; prior API query returned 403. **Severity/status:**
high / BLOCKED. After authorization, inspect main branch rules/rulesets, select
actual observed required checks, verify enforcement on an authorized PR and
record authoritative settings evidence. Never infer contexts from local job
labels. **Deliverables:** sanitized rule evidence, real check names and test PR
URL. **Pass:** independently confirmed enforcement on intended branch.
**Approval:** repository administrator and repository owner.

## Final approval and intake

For each artifact use [intake index](../release-evidence/PHASE9_INTAKE_INDEX.md):
record hash and provenance, protect raw originals, then have an independent
reviewer evaluate completeness and technical validity. Submission is not
verification. The release authority receives all verified gate reports, APK
identity and independent signature comparison, real workflow URLs, protection
confirmation and unresolved-risk register. Software QA lead approves Python;
security QA approves JVM; the approvers above approve other gates. Only the
release authority may approve release, and that does not automatically authorize
publication or deployment. Mandatory security, signing and integration gaps
keep the decision **RELEASE BLOCKED**.
