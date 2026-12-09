# Phase 8 evidence audit — 2026-12-09 UTC

**Decision: RELEASE BLOCKED.** Auditor: Arena.ai agent, acting in the requested
independent audit role. This is not an independent human or organizational
attestation; an authorized reviewer must review and sign off. No newly supplied
external build, signing, hardware, installer or CI evidence was found in the
workspace. The evidence folders contained only explicitly pending templates.
Previous local summaries are secondary reports, not original external logs.

## Intake and integrity

Intake began at 06:19 UTC on `arena/efda0bbc-tandem`, HEAD
`497c95e09d26785134b2e3b017b500e394748c24`. The pre-handoff frozen baseline
lists 14 tracked modifications and 23 untracked files. All **37/37** recorded
SHA-256 content hashes match, and all 23 original untracked paths exist.
The 11 post-baseline additions are the Phase 7 handoff and evidence package;
there is no earlier frozen hash against which those additions can be compared.
A hash identifies bytes, not who produced them or whether a test is valid.
The current source is a dirty worktree: HEAD alone does not identify the tested
candidate. Details and current intake hashes are in [the index](../PHASE8_INDEX.md).

No external operator, test date, device, command, exit code, raw artifact or
approval was supplied in any gate-specific folder. It is therefore impossible
to assess an external result's authenticity, environment, timing, stale source
revision, signing certificate, or technical relevance. No claimed external
result is rejected as a failure; it is **absent**. Existing prior phase reports
have timestamps and commands but are manually authored summaries and their raw
outputs were not retained in this evidence directory. Historical desktop claims
in `docs/RELEASING.md` do not establish coverage of this candidate.

## Auditor-run local evidence

[`phase8-local-regression.txt`](phase8-local-regression.txt) captures actual
command output in this sandbox, 2026-12-09 06:19:53–06:20:11 UTC: Python
unittest **49 passed, exit 0**, compileall exit 0, shell syntax exit 0, and JVM
harness exit 0. The harness exercised JDK loopback TLS, pin mismatch, shared
proof vectors, 96,000 queue operations and bounded DNS retries using Android
API stubs. Installer cases include process SIGKILL, interrupted recovery and
an actual EXDEV result on disposable ext4/tmpfs paths. These are local
machine-generated command outputs captured by the auditing agent, not
independently signed or externally witnessed evidence. The Python test suite
also uses mocked desktop backends and mocked parts of installation.

[`phase8-environment-ci.txt`](phase8-environment-ci.txt) captures a read-only
remote/environment check at 06:20:21 UTC: the workspace is ext4, `/dev/shm`
tmpfs; `sdkmanager`, `adb`, `apksigner`, GNOME, Hyprland, `/dev/uinput`, a
Wayland session and session bus are absent. The repository query reports
`salman-cc/tandem`, default branch `main`, viewer permission ADMIN; workflow
list was empty and 20-run query returned `[]`. Main branch protection returned
HTTP 403. No remote ref for this branch was returned. Empty responses establish
only what this integration can see, not that no inaccessible run or protection
exists anywhere. Neither remote observation nor local tests is human signed off.

## Gate reconciliation

Previous statuses come from `docs/EXTERNAL_RELEASE_HANDOFF.md`. All current
statuses are unchanged; no release gate is promoted on documentation alone.
Required approvals are pending from the listed roles.

| Gate | Previous → current | Verification, conclusion and remaining limitations | Approval / action |
|---|---|---|---|
| Python | VERIFIED locally → VERIFIED locally | Re-executed full local suite; 49/49, exit 0. This is not an Android or physical desktop test. | Software QA reviews log and candidate identity. |
| JVM security | PARTIALLY VERIFIED → PARTIALLY VERIFIED | Re-ran actual JDK proof/TLS, pin and stress harness; Android API stubs and JDK provider limit scope. | Security QA reviews; Android engineer demonstrates platform behavior. |
| Android build and lint | BLOCKED → BLOCKED | No submitted Gradle logs, reports, complete SDK or release artifact; actual compile, tests, lint and packaging not demonstrated. | Android engineer supplies versions, task results, exit codes and matching candidate artifact; reviewer signs. |
| Android networking | BLOCKED → BLOCKED | No device/emulator results for candidate discovery, fallback, DNS, TLS timeout/mismatch, cancellation, cleanup or executor termination; JVM DNS is insufficient. | Android engineer supplies per-case Android logs and security review. |
| Production signing | BLOCKED → BLOCKED | No APK, `apksigner` output, independent fingerprint or authorization supplied; `apksigner` unavailable. A valid signature alone would not establish production identity. | Key custodian supplies authorized signature verification and independent fingerprint comparison, bound to the candidate; reviewer signs. No private material is needed by auditor. |
| GNOME | BLOCKED → BLOCKED | No physical test record for RemoteDesktop, active reset, delayed acknowledgement, teardown/restart, mapping or stuck contacts. | Linux desktop tester executes and documents every case; independent review. |
| Hyprland | BLOCKED → BLOCKED | No physical uinput, recreation, mapping, scaling, multitouch, multi-monitor or cleanup evidence. | Linux desktop tester executes every case; independent review. |
| Installer | PARTIALLY VERIFIED → PARTIALLY VERIFIED | Local SIGKILL and EXDEV rerun passed; no external representative target-storage, device-fault or physical power-cut record. Process-kill is not power-loss evidence. | Linux release engineer and storage reviewer provide target-storage and approved power-interruption results, recording storage durability assumptions. |
| GitHub Actions | BLOCKED → BLOCKED | Current remote run query returned empty; no run URL, revision, job results or observed status contexts supplied. YAML parsing is not remote execution. | Maintainer obtains publication authorization and supplies successful real workflow runs for exact candidate. |
| Branch protection | BLOCKED → BLOCKED | Read-only API failed with 403; actual rule and required contexts cannot be verified. | Administrator independently inspects and, only when separately authorized, configures observed checks and supplies verification. |

## Security and failure-class boundaries

- Local GNOME callback fencing does **not** cancel a D-Bus operation already
  submitted to Mutter; linked-session teardown and reattachment remain unproven
  on physical hardware. Preserve quarantine and explicit stop/wait/restart.
- Do not use a debug key, a newly generated production key, or a fingerprint
  inferred from the same untrusted APK as a production identity reference.
- Installer simulated failures, SIGKILL, actual EXDEV, physical power loss and
  storage-device fault simulation are distinct. Only the first three have local
  evidence; no physical power cut or storage fault simulation is supplied.
  Durability depends on storage honoring file and directory fsync and atomic
  same-filesystem rename; ancillary system changes are not transactional.

## Git and publication boundary

At intake 14 tracked files were modified, 34 files untracked, none staged;
tracked diff was 909 insertions and 229 deletions. All tracked names and the 23
original untracked names are in the frozen baseline. Phase 8 adds only this
audit, its index, and the two local logs. No baseline, template, original
operator evidence, implementation or workflow was overwritten. No commit,
push, workflow dispatch or branch-protection change was made.

Formal release approval requires same-candidate evidence and reviewer sign-offs
for software, Android, signing, desktop, installer and CI/CD plus a release
administrator. This assessment does not authorize publication.
