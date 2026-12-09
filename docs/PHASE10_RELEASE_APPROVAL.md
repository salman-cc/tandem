# Release approval and dependency matrix — PENDING

**Decision: RELEASE BLOCKED.** Blank or pending signatures are not approval.
All sign-offs must identify the actual person, date/timezone, candidate manifest
identity, evidence references, explicit approve/reject and unresolved limitations.
No approval or publication authorization has been given.

| Approval | Required evidence and authority | Person / date / decision |
|---|---|---|
| Software engineering and QA | Approved exact source snapshot; 49-test local regression plus candidate-specific reruns when relevant changes occur; QA lead and engineering review | PENDING |
| Android engineering and QA | Actual Gradle debug/release, unit/lint/package logs, SDK/version evidence and all device network scenarios; Android build engineer and QA lead | PENDING |
| Security and signing | Authorized production APK hash, actual `apksigner` output and independent production fingerprint comparison; key custodian and security/release authority | PENDING |
| Linux desktop engineering | Physical GNOME and Hyprland case records, recovery, mapping and logs; Linux QA/QA lead | PENDING |
| Linux release engineering | Target filesystem/rollback/recovery and separately authorized power-fault evidence or explicit unresolved durability risk; release engineering lead | PENDING |
| CI and repository administration | Actual successful workflow URLs, exact candidate SHA/contexts and authoritative required-protection verification; maintainer, engineering lead, administrator and owner | PENDING |
| Release authority | All mandatory gate evidence and approvals refer to same candidate; independently review security and remaining-risk register; explicitly approve or reject | PENDING |

## Execution dependencies

1. **Candidate source review** — maintainer approves selected files and a full
   candidate identity; the local archive is a proposed review artifact only.
2. After candidate review, Android environment provisioning, GNOME, Hyprland,
   and disposable installer setup may proceed **in parallel**, after human
   assignment and appropriate safety/access authorizations.
3. Android environment → actual compilation, unit tests and lint → debug APK →
   Android networking. Release packaging and production signing also require
   Android environment plus a custodian, authorized key and independent
   fingerprint; networking and signing can run independently once prerequisites
   are met. Physical phone tests additionally need a suitable tested app build.
4. A separately authorized candidate commit/push → actual remote CI execution
   and recorded contexts → separately authorized administrator inspection and
   configuration/verification of branch protection. Never bypass publication or
   setting authorization to satisfy these dependencies.
5. All mandatory gate records → independent release audit → explicit final
   release authority decision. Publication/deployment requires its own explicit
   authorization even after approval. No delivery date is implied.

## Stop conditions and remaining blockers

| Blocker | Human next action |
|---|---|
| Android environment and networking | Assign Android release/QA engineers; provision official SDK/Gradle and controlled device lab; run board packets A/B. |
| Production signing | Assign authorized custodian; obtain private key access and independent fingerprint through approved channels, then verify APK without sharing secrets. |
| GNOME / Hyprland | Assign and obtain acceptance from desktop engineers; provision real systems and safely execute packets D/E. |
| Installer durability | Assign Linux release engineer; provision disposable representative storage and obtain separate authorization for physical power testing. |
| GitHub Actions | Maintainer reviews candidate and obtains explicit authorization before commit/push; record actual run URLs. |
| Branch protection | Administrator obtains actual check contexts and authorized access; verify rules and enforcement without bypassing permissions. |
| Independent audit / release approval | Provide all evidence tied to the same candidate and obtain actual named dated sign-offs. |

If any mandatory environment, identity, human acceptance, authorization, actual
workflow or protection evidence is missing, stop and preserve the candidate;
do not promote release status or invent completion.
