package io.github.saharshbaiju.tandem

import java.io.IOException
import java.net.InetAddress
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import org.junit.Assert.*
import org.junit.Test

class BoundedDnsResolverTest {
    @Test fun stuckLookupsRemainBoundedAcrossRetriesAndNumericHostsWork() {
        val entered = CountDownLatch(1)
        val release = CountDownLatch(1)
        val calls = AtomicInteger()
        val resolver = BoundedDnsResolver(1, 2) {
            calls.incrementAndGet(); entered.countDown()
            // Model an uninterruptible platform resolver.
            while (true) {
                try { if (release.await(100, TimeUnit.MILLISECONDS)) break }
                catch (_: InterruptedException) { }
            }
            InetAddress.getByName("127.0.0.1")
        }
        try {
            repeat(20) {
                try { resolver.resolve("blocked.example", 10); fail("must time out") }
                catch (_: IOException) { }
            }
            assertTrue(entered.await(1, TimeUnit.SECONDS))
            assertEquals(1, calls.get())
            assertTrue(resolver.resolve("127.0.0.1", 10).isLoopbackAddress)
        } finally {
            release.countDown()
            resolver.shutdownForTest()
        }
    }
}
