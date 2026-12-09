# PENDING EXECUTION — release acceptance and sign-off

Candidate commit and full snapshot identity: PENDING. Release decision:
**RELEASE BLOCKED** until evidence is reviewed. Each approver records name or
role, date/timezone, explicit approve/reject, limitations and links to sanitized
records. A blank or pending signature is not approval.

- [ ] Software engineering: Python regression and JVM security reports; review
  unresolved security risks, protocol vectors, revocation and changes.
- [ ] Android build engineer: JDK/SDK versions, license status, actual Gradle
  debug, unit, lint, release build and artifact hash; Android networking cases.
- [ ] Key custodian: authorized release APK hash, `apksigner` verification and
  independent certificate fingerprint comparison, without any key material.
- [ ] Linux desktop engineer: both real GNOME and Hyprland case records,
  environment, mapping, failure/recovery logs and limitations.
- [ ] Installer reliability engineer: representative target filesystem,
  process interruption, fsync/rename, backup/recovery and power-loss evidence,
  including ancillary non-transactional changes and unresolved limitations.
- [ ] CI/CD maintainer: successful actual workflow URLs, results and exact
  observed check contexts; admin-verified required protection.
- [ ] Release administrator: confirm all mandatory evidence and approvals refer
  to the identical candidate, resolve residual risks and explicitly authorize
  release. Publication itself requires separate authorization.

Approval records and decision rationale: PENDING.
Mandatory security, production signing or integration gates outstanding =>
**RELEASE BLOCKED**; documentation alone does not change any gate.
