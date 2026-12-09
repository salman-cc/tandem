package io.github.saharshbaiju.tandem

import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.security.MessageDigest
import java.security.KeyStore
import java.net.Socket
import javax.net.ssl.KeyManagerFactory
import javax.net.ssl.SSLContext
import javax.net.ssl.SSLServerSocket
import javax.net.ssl.SSLSocket
import java.security.cert.CertificateException
import java.security.cert.CertificateFactory
import java.security.cert.X509Certificate
import java.util.Properties
import org.junit.Assert.*
import org.junit.Test

class ProtocolTest {
    private fun hex(s: String) = s.chunked(2).map { it.toInt(16).toByte() }.toByteArray()

    @Test fun sharedProofVectors() {
        val p = Properties().apply { ProtocolTest::class.java.getResourceAsStream("/protocol-v2.properties")!!.use { load(it) } }
        for (role in listOf("client", "server")) {
            assertArrayEquals(hex(p.getProperty(role + "Proof")), SecureChannel.proof(role,
                p.getProperty("key"), hex(p.getProperty("fingerprint")),
                hex(p.getProperty("clientNonce")), hex(p.getProperty("serverNonce"))))
        }
    }

    @Test fun certificatePinRejectsMismatchBeforeAuthentication() {
        val cert = ProtocolTest::class.java.getResourceAsStream("/test-cert.pem")!!.use {
            CertificateFactory.getInstance("X.509").generateCertificate(it) as X509Certificate
        }
        val pin = MessageDigest.getInstance("SHA-256").digest(cert.encoded)
        SecureChannel.PinningTrustManager(pin).checkServerTrusted(arrayOf(cert), "EC")
        pin[0] = (pin[0].toInt() xor 1).toByte()
        try {
            SecureChannel.PinningTrustManager(pin).checkServerTrusted(arrayOf(cert), "EC")
            fail("mismatched certificate was accepted")
        } catch (e: CertificateException) {
            assertTrue(SecureChannel.isCertificateMismatch(e))
        }
    }

    @Test fun tlsHandshakeRejectsWrongPin() {
        val store = KeyStore.getInstance("PKCS12").apply {
            ProtocolTest::class.java.getResourceAsStream("/tls-test.p12")!!.use {
                load(it, "test-only".toCharArray())
            }
        }
        val managers = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm()).apply {
            init(store, "test-only".toCharArray())
        }
        val context = SSLContext.getInstance("TLS").apply { init(managers.keyManagers, null, null) }
        val server = context.serverSocketFactory.createServerSocket(0) as SSLServerSocket
        server.soTimeout = 3000
        val peer = Thread {
            try { (server.accept() as SSLSocket).use { it.startHandshake() } }
            catch (_: Exception) { /* client rejected the certificate */ }
        }.apply { start() }
        try {
            val pin = MessageDigest.getInstance("SHA-256").digest(store.getCertificate("test-only").encoded)
            pin[0] = (pin[0].toInt() xor 1).toByte()
            Socket("127.0.0.1", server.localPort).use { raw ->
                raw.soTimeout = 3000
                try {
                    SecureChannel.wrap(raw, "127.0.0.1", server.localPort, pin)
                    fail("mismatched TLS certificate accepted")
                } catch (e: Exception) {
                    assertTrue(SecureChannel.isCertificateMismatch(e))
                }
            }
        } finally {
            server.close(); peer.join(4000)
            assertFalse(peer.isAlive)
        }
    }

    @Test fun framingRoundTripAndTruncation() {
        val output = ByteArrayOutputStream()
        FrameWriter(output).send("TUCH", byteArrayOf(1, 2, 3))
        val bytes = output.toByteArray()
        assertArrayEquals(byteArrayOf(84, 85, 67, 72, 0, 0, 0, 3, 1, 2, 3), bytes)
        val frame = FrameReader(ByteArrayInputStream(bytes)).next()!!
        assertEquals("TUCH", frame.type)
        assertArrayEquals(byteArrayOf(1, 2, 3), frame.body)
        assertNull(FrameReader(ByteArrayInputStream(bytes.copyOf(9))).next())
    }

    @Test(expected = IOException::class) fun oversizedFrame() {
        FrameReader(ByteArrayInputStream(byteArrayOf(72, 69, 76, 79, 0, 0, 4, 1))).next(1024)
    }
}
