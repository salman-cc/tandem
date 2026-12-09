package org.json

// Compile-only Android API shim. The JVM harness never calls these methods.
@Suppress("UNUSED_PARAMETER")
class JSONObject {
    constructor()
    constructor(text: String)
    fun put(key: String, value: Any?): JSONObject = throw UnsupportedOperationException("Android-only API")
    fun optString(key: String, fallback: String = ""): String = throw UnsupportedOperationException("Android-only API")
    fun optDouble(key: String, fallback: Double): Double = throw UnsupportedOperationException("Android-only API")
    fun optBoolean(key: String, fallback: Boolean): Boolean = throw UnsupportedOperationException("Android-only API")
}
