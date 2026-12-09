# Phase 7 baseline snapshot — 2026-12-09 06:13 UTC

This is the state **before** the Phase 7 handoff files were created, not a
release candidate or approval to commit. Branch `arena/efda0bbc-tandem`, HEAD
`497c95e09d26785134b2e3b017b500e394748c24` (based on main). Worktree had 14
tracked modified files, no staged changes and exactly 23 untracked files.
Tracked diff: 909 insertions, 229 deletions; it excludes every untracked file.

## Tracked modifications

- `CONTRIBUTING.md`
- `android/app/build.gradle.kts`
- `android/app/src/main/java/io/github/saharshbaiju/tandem/ConnectTarget.kt`
- `android/app/src/main/java/io/github/saharshbaiju/tandem/SecureChannel.kt`
- `android/app/src/main/java/io/github/saharshbaiju/tandem/StreamSession.kt`
- `android/gradle/wrapper/gradle-wrapper.properties`
- `docs/RELEASING.md`
- `docs/SECURITY.md`
- `install.sh`
- `linux/backends/gnome.py`
- `linux/phone_input.py`
- `linux/secure_link.py`
- `linux/tandemd.py`
- `linux/uinput_touch.py`

## Untracked inventory and purpose

These files were already present, not necessarily approved for publication.
The PKCS#12 and PEM files are documented test-only TLS fixtures; a maintainer
must independently review all files before staging, including binary contents.

- `.github/workflows/verify.yml` — local verification workflow.
- `android/app/src/main/java/io/github/saharshbaiju/tandem/BoundedDnsResolver.kt` — bounded resolver implementation.
- `android/app/src/main/java/io/github/saharshbaiju/tandem/BoundedNalQueue.kt` — bounded NAL queue implementation.
- `android/app/src/test/java/io/github/saharshbaiju/tandem/BoundedDnsResolverTest.kt` — Android local unit test.
- `android/app/src/test/java/io/github/saharshbaiju/tandem/BoundedNalQueueTest.kt` — Android local unit test.
- `android/app/src/test/java/io/github/saharshbaiju/tandem/ProtocolTest.kt` — Android local unit test.
- `android/app/src/test/resources/protocol-v2.properties` — shared protocol test vectors.
- `android/app/src/test/resources/test-cert.pem` — test-only TLS fixture.
- `android/app/src/test/resources/tls-test.p12` — test-only TLS fixture.
- `docs/ENGINEERING_TRACKER.md` — engineering, validation or release tracking documentation.
- `docs/HARDWARE_VALIDATION.md` — engineering, validation or release tracking documentation.
- `docs/PHASE6_RELEASE_GATE.md` — engineering, validation or release tracking documentation.
- `docs/RELEASE_BLOCKERS.md` — engineering, validation or release tracking documentation.
- `docs/RELEASE_GATE.md` — engineering, validation or release tracking documentation.
- `docs/VALIDATION.md` — engineering, validation or release tracking documentation.
- `tests/jvm/QueueDnsValidation.kt` — JVM security, DNS and queue harness.
- `tests/jvm/stubs/android/util/Base64.kt` — compile-only Android API stub.
- `tests/jvm/stubs/org/json/JSONObject.kt` — compile-only Android API stub.
- `tests/run_jvm_checks.sh` — JVM harness runner.
- `tests/test_cross_filesystem.py` — installer EXDEV test.
- `tests/test_install.py` — installer recovery and failure tests.
- `tests/test_security.py` — protocol and revocation tests.
- `tests/test_touch.py` — touch and recovery tests.

## Environment and remote observation

- Python suite: phase 6 passed 49 tests; test files above cover installer,
  security, GNOME/uinput mocks and real EXDEV. Android unit tests cover resolver,
  queue and protocol; JVM harness uses stubs and JDK loopback TLS.
- PATH has no Java, Kotlin, Gradle, `sdkmanager`, `adb` or `apksigner`; ephemeral
  `/tmp` JDK 17.0.9 and Kotlin 2.0.21 work. SDK, platform 36 and build-tools
  36.0.0 remain unavailable; phase 6 trust and network diagnosis is in
  `docs/PHASE6_RELEASE_GATE.md`.
- Linux 6.1.158+, ext4 workspace (`rw,relatime,discard`), tmpfs `/dev/shm`;
  no `/dev/uinput`, `/dev/dri`, session D-Bus, Wayland, GNOME or Hyprland.
- `origin` fetch/push: `https://github.com/salman-cc/tandem.git`. No remote
  branch ref was returned for this branch. `gh` authenticated; viewer role
  ADMIN, but branch protection API returned 403 (integration access). Workflow
  list and run list empty. `pages.yml` tracked; `verify.yml` untracked.
- Existing release references: `docs/PHASE6_RELEASE_GATE.md`,
  `docs/RELEASE_GATE.md`, `docs/RELEASE_BLOCKERS.md`, `docs/VALIDATION.md`,
  `docs/HARDWARE_VALIDATION.md`, `docs/RELEASING.md`,
  `docs/ENGINEERING_TRACKER.md`, and `CONTRIBUTING.md`.

## Content identity at freeze

SHA-256 values below cover tracked-modification content and every untracked
file as observed; they are not publisher checksums or approval to commit. They
are not a replacement for preserving the worktree, the git diff or a proper
review. Paths have no newline characters in this snapshot.

```text
fbd8384d9ac87deef969c9f5f63b98788fa11c39357700de48ffbcb460fae928  CONTRIBUTING.md
2dab3d9a578eb2483dd296e2ac5464b4b7de43ee0efa2daf6b74792746f49315  android/app/build.gradle.kts
80c7d690a1688fdcf6df7de5a6b154b0afb12d0680b676837a61de1101c436db  android/app/src/main/java/io/github/saharshbaiju/tandem/ConnectTarget.kt
c96b03ed53506a708b62c11394e62054596cb1077065f2ddecb0503f7a8933f6  android/app/src/main/java/io/github/saharshbaiju/tandem/SecureChannel.kt
aefef5aa35fb0bc08baa691847ae80a00f60febbc1faaa3a9692ffa80ac6b1c9  android/app/src/main/java/io/github/saharshbaiju/tandem/StreamSession.kt
20b87cf5899bc8b4d0ef0cfe7fef3c549d17fb6936a63ae11d58e8c3b56306a7  android/gradle/wrapper/gradle-wrapper.properties
43a38f1213b8b253fd5496b3778e3834f5cea255a4615323ad2adbfca84f4074  docs/RELEASING.md
5569cf48a005e03bc7fff6164e9e4e37ad7b597ded3a5a087504a34fcc8a78cb  docs/SECURITY.md
3b8710585a71cee0e4ff73f539b33f8655ce4a0d5c2f6bf77fe434d187bc5565  install.sh
a84a5203d00991f3e3f9d22c43235cd25e7e6bdb5888c6c54545656bd1ec5e5d  linux/backends/gnome.py
15d85aae48d9de429fe759a54ae43b543c0491429bedcbda34b4856ff86d5088  linux/phone_input.py
1dcf8005e25708ced5ef3ed716b23716a8e667835b0e42f1e51768e9bfa94ea5  linux/secure_link.py
265cca4d3b4841c249044799b415c0d6af4063cbaad87733a71ff753420f9e13  linux/tandemd.py
c78fda1a707f6551fb0ec38f2527543cee24b6b37de2ba0015050edf23496eb4  linux/uinput_touch.py
1db77bef4a719f0a9455a42230256754f281f618a23fa2f58eb516f5629a5a54  .github/workflows/verify.yml
7bb1359b553b3be852e2c622d7ccd32ea3035e5ec74a85361bbc8707031b7f9a  android/app/src/main/java/io/github/saharshbaiju/tandem/BoundedDnsResolver.kt
432e19e1fd13e0afe8a44376416b2b173e134ffac71f6c43a857d31bd5870284  android/app/src/main/java/io/github/saharshbaiju/tandem/BoundedNalQueue.kt
09a01798e4100a3dcd3ae64b8204243ac579cff6b15431bce395eb9f7845f09c  android/app/src/test/java/io/github/saharshbaiju/tandem/BoundedDnsResolverTest.kt
f65167227f36daa9f09141371ec0622add6d3a6b0295e125f0e964deeae4190e  android/app/src/test/java/io/github/saharshbaiju/tandem/BoundedNalQueueTest.kt
e52483a862422d68b6fe3a47af987279f9e1b86de1bb2c1e9c72ff07b10e96ae  android/app/src/test/java/io/github/saharshbaiju/tandem/ProtocolTest.kt
2923368f9a8a900d165c95a46a54fafdbf5bee9db5729aa87ac3c27f43db5f04  android/app/src/test/resources/protocol-v2.properties
4ccef8a63b562bb517a113bdf5ccd015d73cac71ab2a16b66b197059b91ea721  android/app/src/test/resources/test-cert.pem
9b74345d7bb470afc2064f9e99c9cc6aa0093a7d9c3f70ca4694c7efb43259a2  android/app/src/test/resources/tls-test.p12
121048c40a2cb76a2270dfba2d10488276aee061d5e587107de2901e5438b906  docs/ENGINEERING_TRACKER.md
b0273f33b2f2421065351827bf060fd8e11035ba935cbc3af1170c2f3155c727  docs/HARDWARE_VALIDATION.md
b4b96ee434165f7b01c1b47a78f259919eea6cffd99d1fd6b165860327294df5  docs/PHASE6_RELEASE_GATE.md
0a3e024772bca20b6da968f4b31eec3ecca481c0be198be3e276b268a90fdc6d  docs/RELEASE_BLOCKERS.md
e0abee0293ae651a516dda1219766b4b3100c09b712683ab10154b04171323fc  docs/RELEASE_GATE.md
604cdf96e7180933a1f7b47dbf876884c45c57e3e2d95709dc1228f8a5c33e3c  docs/VALIDATION.md
10085a441e16b9811025908b8cd3840cef72b052b01fda5fa285356b4be4f353  tests/jvm/QueueDnsValidation.kt
d2f4f0485d8c25ffc3302f9b6c662935801533f28fe726f8064be02271bce461  tests/jvm/stubs/android/util/Base64.kt
58bd20fb20e601b3dc572650f99ebbe7fe302dd6e2bb1022dd7fd040daa386e5  tests/jvm/stubs/org/json/JSONObject.kt
97f6e74df85513a0bea3e45e8be865444df33a27eca4ff6c97c9016d987050e1  tests/run_jvm_checks.sh
a8dcb44477e7c6c4c655be90e1668204919874412fea0308117ec331d5314d45  tests/test_cross_filesystem.py
89f7c036e55a9a3376d7d0ef640296f9bb035ffcaafa90891c933bc8fea04f6b  tests/test_install.py
8fea8c47a1d47c80eb65edd2b41dbd04423382ca70cf2e6864526a759914bd42  tests/test_security.py
cb42b80aa6de2e74b918774bd0b04564578a3ca1a496abbb917f8f2362317e0e  tests/test_touch.py
```
