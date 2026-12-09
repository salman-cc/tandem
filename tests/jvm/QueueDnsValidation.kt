package io.github.saharshbaiju.tandem

import java.io.IOException
import java.net.InetAddress
import java.net.Socket
import java.security.KeyStore
import javax.net.ssl.KeyManagerFactory
import javax.net.ssl.SSLContext
import javax.net.ssl.SSLServerSocket
import java.security.MessageDigest
import java.security.cert.CertificateException
import java.security.cert.CertificateFactory
import java.security.cert.X509Certificate
import java.util.Properties
import java.util.concurrent.*
import java.util.concurrent.atomic.AtomicInteger

fun main() {
    val resourcePath = System.getProperty("tandem.test.resources")
    val fixture = Properties().apply { java.io.File(resourcePath, "protocol-v2.properties").inputStream().use { load(it) } }
    fun hex(s: String) = s.chunked(2).map { it.toInt(16).toByte() }.toByteArray()
    for (role in listOf("client", "server")) {
        val proof = SecureChannel.proof(role, fixture.getProperty("key"),
            hex(fixture.getProperty("fingerprint")), hex(fixture.getProperty("clientNonce")),
            hex(fixture.getProperty("serverNonce")))
        check(proof.contentEquals(hex(fixture.getProperty(role + "Proof"))))
    }
    val cert = java.io.File(resourcePath, "test-cert.pem").inputStream().use {
        CertificateFactory.getInstance("X.509").generateCertificate(it) as X509Certificate
    }
    val pin = MessageDigest.getInstance("SHA-256").digest(cert.encoded)
    SecureChannel.PinningTrustManager(pin).checkServerTrusted(arrayOf(cert), "EC")
    pin[0] = (pin[0].toInt() xor 1).toByte()
    try {
        SecureChannel.PinningTrustManager(pin).checkServerTrusted(arrayOf(cert), "EC")
        error("certificate mismatch accepted")
    } catch (expected: CertificateException) {
        check(SecureChannel.isCertificateMismatch(expected))
    }
    println("PASS security: shared proof vectors and certificate pin mismatch (JVM Android API stubs)")
    val store = KeyStore.getInstance("PKCS12").apply {
        java.io.File(resourcePath, "tls-test.p12").inputStream().use { load(it, "test-only".toCharArray()) }
    }
    val managers = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm()).apply {
        init(store, "test-only".toCharArray())
    }
    val serverContext = SSLContext.getInstance("TLS").apply { init(managers.keyManagers, null, null) }
    val serverCert = store.getCertificate("test-only")
    val serverPin = MessageDigest.getInstance("SHA-256").digest(serverCert.encoded)
    fun tlsTrial(wrongPin: Boolean) {
        val server = serverContext.serverSocketFactory.createServerSocket(0) as SSLServerSocket
        server.soTimeout = 3000
        val thread = Thread {
            try { (server.accept() as javax.net.ssl.SSLSocket).use { it.startHandshake() } }
            catch (_: Exception) { /* mismatch closes the handshake */ }
        }.apply { start() }
        try {
            Socket("127.0.0.1", server.localPort).use { raw ->
                raw.soTimeout = 3000
                val selectedPin = serverPin.copyOf()
                if (wrongPin) selectedPin[0] = (selectedPin[0].toInt() xor 1).toByte()
                try {
                    val (tls, actual) = SecureChannel.wrap(raw, "127.0.0.1", server.localPort, selectedPin)
                    check(!wrongPin && actual.contentEquals(serverPin))
                    tls.close()
                } catch (e: Exception) {
                    check(wrongPin && SecureChannel.isCertificateMismatch(e)) { "Unexpected TLS failure: $e" }
                }
            }
        } finally {
            server.close(); thread.join(4000); check(!thread.isAlive)
        }
    }
    tlsTrial(false); tlsTrial(true)
    println("PASS TLS: local handshake accepts the correct pin and rejects a mismatch")
    val q = BoundedNalQueue<ByteArray>(16L * 1024 * 1024) { it.size }
    check(q.offer(ByteArray(16 * 1024 * 1024)))
    check(!q.offer(ByteArray(1)))
    q.clear()
    repeat(8192) { check(q.offer(ByteArray(0))) }
    check(!q.offer(ByteArray(0)))
    q.clear()
    val threads = Executors.newFixedThreadPool(8)
    val start = CountDownLatch(1)
    val jobs = (0 until 8).map { id -> threads.submit {
        start.await()
        repeat(12000) { n ->
            when (id) {
                in 0..3 -> q.offerOrReset(ByteArray((n % 4096) + 1), ByteArray(0))
                4, 5 -> q.poll(1)
                6 -> if (n % 3 == 0) q.replaceWith(ByteArray(0))
                else -> {
                    val (bytes, items) = q.snapshot()
                    check(bytes == items.sumOf { it.size.toLong() } && bytes in 0L..16L*1024*1024)
                }
            }
        }
    } }
    start.countDown()
    jobs.forEach { it.get(60, TimeUnit.SECONDS) }
    threads.shutdownNow()
    val (bytes, items) = q.snapshot()
    check(bytes == items.sumOf { it.size.toLong() })
    println("PASS queue: 96000 concurrent operations, synchronized accounting and 16 MiB boundary")
    val entered = CountDownLatch(1); val release = CountDownLatch(1); val calls = AtomicInteger()
    val resolver = BoundedDnsResolver(1, 2) {
        calls.incrementAndGet(); entered.countDown()
        while (true) try { if (release.await(100, TimeUnit.MILLISECONDS)) break } catch (_: InterruptedException) {}
        InetAddress.getByName("127.0.0.1")
    }
    try {
        repeat(20) {
            try { resolver.resolve("blocked.example", 10); error("lookup unexpectedly succeeded") }
            catch (_: IOException) {}
        }
        check(entered.await(1, TimeUnit.SECONDS)); check(calls.get() == 1)
        check(resolver.resolve("127.0.0.1", 10).isLoopbackAddress)
        println("PASS DNS: 20 retries with uninterruptible lookup; one worker and numeric fallback")
    } finally { release.countDown(); resolver.shutdownForTest() }
}
