package android.util

// Compile-only Android API shim. The JVM harness never calls these methods.
object Base64 {
    const val URL_SAFE = 8
    const val NO_PADDING = 1
    const val NO_WRAP = 2
    @Suppress("UNUSED_PARAMETER") fun encodeToString(data: ByteArray, flags: Int): String =
        throw UnsupportedOperationException("Android-only API")
    @Suppress("UNUSED_PARAMETER") fun decode(data: String, flags: Int): ByteArray =
        throw UnsupportedOperationException("Android-only API")
}
