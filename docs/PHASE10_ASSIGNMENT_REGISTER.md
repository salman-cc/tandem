# Human assignment register — PENDING

Decision: **RELEASE BLOCKED**. No person has been assigned or contacted and no
one has accepted responsibility. Role names below are not claims of human
availability. Use [execution board](PHASE9_EXECUTION_BOARD.md) for detailed
packets and evidence requirements.

| Workstream | Required role | Assigned person | Acceptance | Current status |
|---|---|---|---|---|
| Android build | Android release engineer | UNASSIGNED | PENDING | BLOCKED |
| Android networking | Android QA engineer | UNASSIGNED | PENDING | BLOCKED |
| Production signing | Authorized key custodian | UNASSIGNED | PENDING | BLOCKED |
| GNOME validation | Linux desktop engineer | UNASSIGNED | PENDING | BLOCKED |
| Hyprland validation | Linux desktop engineer | UNASSIGNED | PENDING | BLOCKED |
| Installer durability | Linux release engineer | UNASSIGNED | PENDING | BLOCKED |
| GitHub Actions | Repository maintainer | UNASSIGNED | PENDING | BLOCKED |
| Branch protection | Repository administrator | UNASSIGNED | PENDING | BLOCKED |
| Final release approval | Release authority | UNASSIGNED | PENDING | BLOCKED |

Allowed lifecycle: UNASSIGNED → ASSIGNED — ACCEPTANCE PENDING → ACCEPTED →
EXECUTING → EVIDENCE SUBMITTED → VERIFIED, with BLOCKED at any point. An actual
person must explicitly confirm responsibility, environment, access, procedure,
evidence deliverables and completion conditions before ACCEPTED; record their
identity and confirmation date through an approved channel. Do not add names or
mark acceptance without a real response. No completion date is promised.

## Copy-ready work orders — not sent

### Android release engineer
Please accept ownership of the Android build gate for the reviewed candidate.
Provision JDK 17, official Gradle 8.11.1, SDK 36/build-tools 36.0.0 and accepted
licenses; follow [packet A](PHASE9_EXECUTION_BOARD.md#packet-a--android-build-and-lint-and-build).
Deliver environment and checksum verification, exact Gradle unit/lint/debug and
release task logs/exit codes, reports and APK hash. Keep credentials private and
never use insecure TLS. Acceptance: actual build, tests, lint and packaging
pass for the identified candidate and release engineering lead reviews evidence.
Confirm availability, access, procedure, deliverables and completion conditions.

### Android QA engineer
Please accept Android network validation. Use an authorized device/emulator,
dedicated server and controlled DNS/TCP/TLS fault environment; follow
[packet B](PHASE9_EXECUTION_BOARD.md#packet-b--android-networking-and-net).
Deliver per-case raw/sanitized records for multiple endpoints, DNS timeout and
retry bounds, TCP/TLS fallback, pin mismatch, cancellation and cleanup/executor
behavior. Do not publish pairing credentials. Acceptance: each case is observed
on Android and independently reviewed, not merely the JVM harness. Confirm
responsibility, environment, access, method, deliverables and completion.

### Authorized key custodian
Please accept production signing verification on an approved private build
host with the authorized keystore and independently recorded production
fingerprint. Follow [custodian instructions](../release-evidence/signing/SIGNING_CUSTODIAN_INSTRUCTIONS.md).
Deliver secure artifact reference, APK hash, `apksigner` output, independent
fingerprint comparison and candidate identity to the security/release authority.
Never share private keys or passwords, generate a replacement key or publish a
debug-signed APK. Acceptance: authorized identity matches the independent
reference and receives security/release approval. Confirm environment, access,
procedure, deliverables and completion conditions.

### GNOME Linux desktop engineer
Please accept physical GNOME validation with an authorized Wayland host, phone,
display and safe delayed-ack fixture. Follow [hardware validation](HARDWARE_VALIDATION.md)
and [packet D](PHASE9_EXECUTION_BOARD.md#packet-d--gnome-physical-session-gnome).
Record environment, simultaneous touch, reset/quarantine, delayed acknowledgement,
linked-session stop/wait/restart, reattachment, mapping and no stale contacts;
include sanitized logs and safe screenshots. A local callback rejection does not
cancel a request already sent to Mutter. Acceptance: physical observations and
independent QA review. Confirm the required access, method and completion.

### Hyprland Linux desktop engineer
Please accept physical Hyprland validation with an authorized host, phone,
uinput access, multiple monitors and safe fault method. Follow
[hardware validation](HARDWARE_VALIDATION.md) and
[packet E](PHASE9_EXECUTION_BOARD.md#packet-e--hyprland-physical-input-hypr).
Deliver environment, device lifecycle, mapping/scaling, multitouch, interruption,
reattachment, duplicate/cleanup and sanitized evidence. Avoid unauthorized
privilege or compositor disruption. Acceptance: physical results and independent
QA review. Confirm responsibility, availability, access, method and completion.

### Linux release engineer
Please accept installer durability testing on representative **disposable**
storage and an isolated VM, following
[packet F](PHASE9_EXECUTION_BOARD.md#packet-f--installer-target-storage-install).
Deliver filesystem/mount/controller details, rename/fsync, failure, journal,
backup, rollback and repeated-recovery results and limitations. Real power-fault
work requires separate authorization and sacrificial equipment; do not equate
SIGKILL with a power cut. Acceptance: requested cases and risk limitations are
reviewed by release engineering. Confirm access, procedure and deliverables.

### Repository maintainer
Please accept CI execution coordination. Review all tracked changes, all
untracked files, candidate hashes, workflow permissions and secrets. Follow
[packet G](PHASE9_EXECUTION_BOARD.md#packet-g--github-actions-ci). Obtain explicit
commit/push authorization before publication; deliver actual run URLs, source
SHA, job results, observed contexts and any rerun evidence. Never trigger Pages
or deploy without separate authorization. Acceptance: actual successful checks
for the approved candidate reviewed by engineering lead. Confirm access and plan.

### Repository administrator
Please accept protection verification after actual CI contexts exist. Follow
[packet H](PHASE9_EXECUTION_BOARD.md#packet-h--branch-protection-protect).
With separately authorized settings access, inspect and confirm required checks
and enforcement on an authorized PR; deliver sanitized settings evidence and
observed contexts. Do not infer protection from a 403 or change settings without
permission. Acceptance: owner-reviewed authoritative verification. Confirm access,
procedure, evidence and completion conditions.

### Release authority
Please accept final release review only after independently reviewed evidence
and sign-offs exist. Use [approval matrix](PHASE10_RELEASE_APPROVAL.md),
[execution board](PHASE9_EXECUTION_BOARD.md) and the candidate manifest. Review
identity, outstanding risks, production certificate, actual builds, physical
results, installer and CI/protection evidence. Deliver a dated, explicit approval
or rejection. Do not infer approval from silence; release approval does not itself
authorize publication or deployment. Confirm responsibility, access to evidence,
procedure and completion conditions.
