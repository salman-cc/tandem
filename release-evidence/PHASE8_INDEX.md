# Phase 8 evidence index

Snapshot at audit intake on 2026-12-09 UTC. The index records evidence and
context reviewed, not test success or provenance authentication. Its own hash
is deliberately excluded to avoid self-reference. SHA-256 is file identity only.
None of these records has an independent human reviewer sign-off. No separate
external evidence submissions were present at intake; all case directories
contained only pending templates. The original 37 frozen source and test
hashes are indexed in `BASELINE.md` and were checked against the worktree.

| Relative path | Type | SHA-256 | Gate | Execution timestamp | Source / operator | Auditor verification and notes |
|---|---|---|---|---|---|---|
| `docs/PHASE6_RELEASE_GATE.md` | Markdown | `b4b96ee434165f7b01c1b47a78f259919eea6cffd99d1fd6b165860327294df5` | Prior local gates | 2026-12-09 05:55 UTC (reported) | Earlier agent; manual report | Uncorroborated historical summary; superseded locally where retested |
| `docs/EXTERNAL_RELEASE_HANDOFF.md` | Markdown | `c9d6c85c31ba984d5da897862e3aaad1dba41b7bdbece7e1a2248b7781e57c6e` | All gates | Not an execution | Earlier agent; plan | Procedure only, no test results |
| `release-evidence/BASELINE.md` | Markdown | `8de907e52e83705b0468fab3044c2213c95bc6f21f2e6e8e2e6ddca01c159aa3` | Source identity | 2026-12-09 06:13 UTC (reported) | Earlier agent; manual snapshot | 37 listed hashes match; source identity, not pass evidence |
| `release-evidence/README.md` | Markdown | `ed312b138dee170ec86a08e9251d492df38b0c0a7bd85e6284dcaf61117330ac` | All gates | Not an execution | Earlier agent; policy | Guidance only |
| `release-evidence/RECORD_TEMPLATE.md` | Markdown | `27df185b9e290a65bc1241a26182e742104f2750e69613730e61818021cf10bc` | All gates | Not an execution | Earlier agent; template | PENDING, not evidence |
| `release-evidence/android/TEMPLATE.md` | Markdown | `31ef8e2b6a5276f5504ba824b1a2344b3109f18b8e053717b06e63ca1634d04d` | Android build/network | Not an execution | Earlier agent; template | PENDING; no submitted external result |
| `release-evidence/signing/TEMPLATE.md` | Markdown | `8fabd60bbc421c67c11077459374579a7348be141fcd607fa68e1660a3e989af` | Production signing | Not an execution | Earlier agent; template | PENDING; no APK or independent fingerprint |
| `release-evidence/gnome/TEMPLATE.md` | Markdown | `ae97b9248a95c561b55aac78e4eb69d9e9d4884480e8b614cac90aa4e241b416` | GNOME | Not an execution | Earlier agent; template | PENDING; no physical result |
| `release-evidence/hyprland/TEMPLATE.md` | Markdown | `0350749b85e4794b4e3b0c2aed303c35d78837fece3b49edc2a890fbeb3091f2` | Hyprland | Not an execution | Earlier agent; template | PENDING; no physical result |
| `release-evidence/installer/TEMPLATE.md` | Markdown | `80c7bcc4fd7d0ad02dcdba3c205ce5c33d40d3d887783463c108db2a4f051942` | Installer | Not an execution | Earlier agent; template | PENDING; no external target or power-loss result |
| `release-evidence/github-ci/TEMPLATE.md` | Markdown | `591797c162f2e4fc1a4df3177f613f347ecf421957b75c27f80dda94a63be2c3` | CI and protection | Not an execution | Earlier agent; template | PENDING; no actual run or protection evidence supplied |
| `release-evidence/summaries/ACCEPTANCE_TEMPLATE.md` | Markdown | `c140a08301efcf1b2d8b91230e218a8e1f181ecc160c34d1159543b841c766ef` | Release approval | Not an execution | Earlier agent; template | PENDING; no approval |
| `release-evidence/summaries/phase8-local-regression.txt` | UTF-8 text log copy | `41954def8b1d1055269be1bd44fe8ae3a2fdbffa65b075d1428bbb49c58448c2` | Python, JVM, installer | 2026-12-09 06:19:53–06:20:11 UTC | Auditing agent; local command output | Observed local pass; stubs/mocks, no external witness |
| `release-evidence/summaries/phase8-environment-ci.txt` | UTF-8 text log copy | `91c06fc6e1ea2fba39ace3c4139318627b2f1d1d7ce11a311fa88b1ffa283aab` | Environment, CI, protection | 2026-12-09 06:20:21 UTC | Auditing agent; local command output | Read-only observation, API 403; no CI run observed |
| `release-evidence/summaries/PHASE8_AUDIT.md` | Markdown | `6623776dc73a9c0a2175112614d24e3f7ed13263cf5a483020aebbe664e43ff5` | All gates | 2026-12-09 UTC | Auditing agent; manual analysis | Audit only; independent human review pending |

## Consistency and omissions

- 37/37 baseline hashes matched; no missing original paths or baseline content changes.
- The seven case/summary folders contained only the six workstream templates and one acceptance template, not duplicate submissions.
- No submitted external operator/timestamp, raw output, APK, APK hash, fingerprint, device log, run URL, context or sign-off was available to cross-check; stale or inconsistent submissions therefore could not be evaluated.
- The prior summary date precedes the fresh audit logs and is not inconsistent. Cross-environment compatibility remains unknown; the snapshot is an uncommitted worktree, not just HEAD.
- The live SHA-256 values above are recorded at index creation; later changes must be separately reviewed, not silently re-indexed. Local outputs are not externally attested.

- The original `.log` captures are ignored by the repository-wide `*.log` rule; the indexed `.txt` files are byte-identical copies retained for portability. The local originals were not changed or removed.
