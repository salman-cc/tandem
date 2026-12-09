# Authorized release-key custodian — PENDING execution

**Owner:** authorized key custodian. **Approval:** custodian and security/release
authority. This instruction is not a signing result. The signing gate stays
**BLOCKED** until the legitimate identity is independently verified.

1. Receive the approved candidate manifest and source snapshot from release
   engineering. Confirm the exact candidate, including uncommitted changes if
   any; HEAD alone is insufficient. Provision JDK 17, official Gradle wrapper
   8.11.1, SDK 36/build-tools 36.0.0 and a private isolated Gradle user home as
   in [the build handoff](../../docs/EXTERNAL_RELEASE_HANDOFF.md#workstream-1--android-build-networking-and-release-signing).
2. Obtain the authorized production configuration and **separately recorded**
   production certificate SHA-256 fingerprint through approved channels. Keep
   private key material outside the repository. Configure `TANDEM_KEYSTORE`,
   `TANDEM_KEYSTORE_PASSWORD`, `TANDEM_KEY_ALIAS` and optional
   `TANDEM_KEY_PASSWORD` using your approved secret mechanism; legacy
   `ASEXT_*` values are also supported. Never put passwords in shell arguments,
   logs, chat or this evidence repository; disable shell tracing. Confirm no
   debug-release opt-in is used. Do not generate a replacement production key.
3. From the candidate's `android/` directory run the real production build:

   ```bash
   ./gradlew :app:assembleRelease
   ```

   Record its actual exit code and sanitized full output privately. Stop on
   failure; do not use an old APK. Never publish a debug-signed artifact.
4. On successful fresh packaging, record the artifact hash and certificate:

   ```bash
   sha256sum app/build/outputs/apk/release/app-release.apk
   "$ANDROID_HOME/build-tools/36.0.0/apksigner" verify --verbose --print-certs app/build/outputs/apk/release/app-release.apk
   ```

   Record the verification exit code, APK SHA-256 and signer certificate
   SHA-256. Compare the complete fingerprint exactly after normalizing case and
   separators to the **independent** reference. A fingerprint copied only from
   this same unverified APK is not independent evidence; a valid APK signature
   alone does not establish its identity. Any mismatch, absent reference, or
   failed verification means STOP / BLOCKED.
5. Provide the actual APK through an approved secure channel. Record a safe
   reference, artifact SHA-256, candidate identity, command outputs and exit
   codes, reference provenance (not the keystore), comparison result, operator,
   date/timezone and responsible approver. The reviewer independently compares
   the fingerprint to the separately controlled reference. Keep raw logs private
   until sanitized; follow [evidence handling](../README.md).

Never request or share the private key or keystore password via the evidence
repository. Never copy the keystore to Git, use a debug signature for production,
or publish or deploy merely because the comparison passed.
