#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
kotlinc "$root/android/app/src/main/java/io/github/saharshbaiju/tandem/BoundedNalQueue.kt" \
  "$root/android/app/src/main/java/io/github/saharshbaiju/tandem/BoundedDnsResolver.kt" \
  "$root/android/app/src/main/java/io/github/saharshbaiju/tandem/SecureChannel.kt" \
  "$root/android/app/src/main/java/io/github/saharshbaiju/tandem/FrameReader.kt" \
  "$root/android/app/src/main/java/io/github/saharshbaiju/tandem/FrameWriter.kt" \
  "$root/tests/jvm/stubs/android/util/Base64.kt" "$root/tests/jvm/stubs/org/json/JSONObject.kt" \
  "$root/tests/jvm/QueueDnsValidation.kt" -include-runtime -d "$tmp/validation.jar"
java -Dtandem.test.resources="$root/android/app/src/test/resources" -jar "$tmp/validation.jar"
