# Phase 6 release evidence and gate tracker

Decision: **RELEASE BLOCKED**. Baseline captured 2026-12-09 05:54 UTC on
`arena/efda0bbc-tandem`, HEAD `497c95e09d26785134b2e3b017b500e394748c24`.
All phase 1–4 work was already uncommitted; it was preserved. This document
is the only repository file created during phase 6. No implementation code,
workflow, credentials or existing worktree changes were altered.

| Gate | Status | Previous and phase 6 evidence | Requirement and owner |
|---|---|---|---|
| Python regression | VERIFIED | 49 tests passed in phase 4 and again on 2026-12-09 05:55 UTC. | Linux maintainer: rerun on release candidate. |
| JVM security | PARTIALLY VERIFIED | JDK TLS, proof vectors, DNS and queue tests passed again with Android compile-only stubs. | Android engineer: run actual Android tests; stubs are not Android integration. |
| Android build and lint | BLOCKED | JDK 17.0.9 exists only at an isolated `/tmp` path. Gradle 8.11.1 archive, Android SDK, build tools, `sdkmanager`, `adb` and `apksigner` are absent. Previous wrapper attempt ended in TLS EOF; no phase 6 Android build ran. | Android build engineer: official Gradle 8.11.1, JDK 17, SDK platform 36 and build-tools 36.0.0 with accepted SDK licenses and network access to official distribution/Google Maven. Run `cd android && ./gradlew :app:testDebugUnitTest :app:lintDebug :app:assembleDebug` and release packaging. |
| Android networking | BLOCKED | Pure-JVM loopback TLS and DNS tests passed; endpoint fallback/cancellation were not exercised on Android. | Android engineer: use an SDK/emulator or device, add/run Android integration cases for fallback, handshake timeout, cancellation and resource cleanup; capture logs. |
| Production signing | BLOCKED | Designated release keystore absent; release environment variables unset; no independent release fingerprint or `apksigner` available. No APK produced. | Release-key custodian: build using the authorized key, run `apksigner verify --verbose --print-certs`, compare with independently recorded production fingerprint. Do not expose secrets. |
| GNOME | BLOCKED | No GNOME, Wayland session, session D-Bus, GPU device or phone. Existing D-Bus tests are mocked. | Desktop tester: follow `HARDWARE_VALIDATION.md`; verify reattachment and no stuck contacts after explicit stop/start. Already-submitted Mutter requests cannot be claimed cancelled. |
| Hyprland | BLOCKED | No Hyprland, `/dev/uinput`, Wayland or phone. | Desktop tester: follow `HARDWARE_VALIDATION.md` on authorized hardware; record mapping, scaling, multitouch, recovery and device cleanup. |
| Installer | PARTIALLY VERIFIED | This run repeated disposable ext4 SIGKILL/rollback and actual ext4-to-tmpfs `EXDEV` tests; all passed. | Linux maintainer: validate target storage and actual power-loss behavior. Process termination is not a power-cut test; filesystem and device must honor rename/fsync semantics. |
| GitHub Actions | BLOCKED | Local YAML parsed; remote workflow/run lists were empty; local `verify.yml` is untracked and current branch has no remote ref. No workflow URL or actual check contexts exist for these changes. | Repository maintainer: after explicit publication authorization, push only the current branch and observe actual PR/push runs; record URLs and contexts. |
| Branch protection | BLOCKED | Repository is `salman-cc/tandem`, default `main`. Authenticated viewer permission reports ADMIN, but protection API returned 403 from this integration; settings are not verified. | Repository administrator: after checks actually run, inspect `Settings → Branches` or rulesets, require the observed Linux and Android contexts, and verify on a PR. No remote setting was changed. |

## Phase 6 execution evidence

At 2026-12-09 05:55:08–05:55:23 UTC on Linux 6.1.158+ (workspace ext4,
`/dev/shm` tmpfs):

- `python3 -m unittest discover -s tests -v`: **49 passed**, including the
  cross-filesystem and installer recovery tests.
- `python3 -m compileall -q linux tests`, `bash -n` for installer/launchers,
  and `git diff --check`: passed.
- Both workflow files parsed as YAML. `verify.yml` declares push and PR
  triggers and `contents: read`; this does not establish remote execution.
- `tests/run_jvm_checks.sh` with the isolated JDK 17.0.9 and Kotlin 2.0.21:
  shared proofs and JDK loopback TLS pin checks, 96,000 queue operations and
  bounded DNS retries passed. Android framework APIs were stubbed.

## Build network and trust diagnosis

The 8.11.1 cache contains only a zero-byte `.part` and zero-byte lock file; no
Java build process was visible. The original files were not moved, overwritten
or deleted: an empty separate `GRADLE_USER_HOME` was prepared under `/tmp` to
isolate any future attempt. The checksum in the wrapper matches Gradle's
GitHub release metadata, but no complete archive was present to hash.

No HTTP(S) proxy environment variables were set. System `curl` reached the
allowed `github.com` endpoint (HTTP 200), but the isolated JDK's default
truststore rejected the same endpoint with `PKIX path building failed`.
OpenSSL using the system trust bundle verified the sandbox's E2B proxy CA.
In a temporary copy of the JDK truststore, importing that **already
system-trusted** CA allowed the same JDK HTTPS probe to return HTTP 200 with
certificate validation enabled. The system and JDK installations were not
modified and TLS verification was never disabled. This diagnoses an additional
truststore mismatch; it does not prove connectivity to the Gradle or Android
SDK distribution hosts, which are outside this sandbox's permitted outbound
hosts. No unofficial Gradle distribution, SDK or replacement signing key was
used, and no SDK license was bypassed.

For actual Android and hardware execution commands, see `VALIDATION.md`,
`RELEASING.md`, and `HARDWARE_VALIDATION.md`. A successful debug build is not
release-signing evidence.
