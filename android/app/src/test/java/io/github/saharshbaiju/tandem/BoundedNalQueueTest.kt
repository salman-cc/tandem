package io.github.saharshbaiju.tandem

import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import org.junit.Assert.*
import org.junit.Test

class BoundedNalQueueTest {
    @Test fun boundaryAndRecovery() {
        val q = BoundedNalQueue<ByteArray>(16) { it.size }
        repeat(8192) { assertTrue(q.offer(ByteArray(0))) }
        assertFalse(q.offer(ByteArray(0)))
        q.clear()
        assertTrue(q.offer(ByteArray(16)))
        assertFalse(q.offer(ByteArray(1)))
        q.replaceWith(ByteArray(0))
        assertEquals(0L, q.snapshot().first)
        assertTrue(q.offer(ByteArray(16)))
        assertEquals(0, q.poll(1)!!.size)
        assertEquals(16, q.poll(1)!!.size)
        assertEquals(0L, q.snapshot().first)
        assertFalse(q.offer(ByteArray(17)))
        repeat(100) {
            assertTrue(q.offerOrReset(ByteArray(16), ByteArray(0)))
            assertFalse(q.offerOrReset(ByteArray(1), ByteArray(0)))
            assertEquals(0L, q.snapshot().first)
            assertEquals(0, q.poll(1)!!.size)
        }
    }

    @Test fun concurrentAccounting() {
        val q = BoundedNalQueue<ByteArray>(1024) { it.size }
        val pool = Executors.newFixedThreadPool(6)
        val start = CountDownLatch(1)
        val jobs = (0 until 6).map { id -> pool.submit {
            start.await()
            repeat(5000) { n ->
                when (id) {
                    0, 1, 2 -> q.offer(ByteArray((n % 71) + 1))
                    3 -> q.poll(1)
                    4 -> if (n % 5 == 0) q.replaceWith(ByteArray(0))
                    else -> {
                        val (bytes, items) = q.snapshot()
                        assertEquals(items.sumOf { it.size.toLong() }, bytes)
                        assertTrue(bytes in 0L..1024L)
                    }
                }
            }
        } }
        start.countDown()
        jobs.forEach { it.get(30, TimeUnit.SECONDS) }
        pool.shutdownNow()
        val (bytes, items) = q.snapshot()
        assertEquals(items.sumOf { it.size.toLong() }, bytes)
    }
}
