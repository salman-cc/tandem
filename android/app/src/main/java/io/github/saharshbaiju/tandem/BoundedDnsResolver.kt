package io.github.saharshbaiju.tandem

import java.io.IOException
import java.net.InetAddress
import java.util.concurrent.ArrayBlockingQueue
import java.util.concurrent.ExecutionException
import java.util.concurrent.RejectedExecutionException
import java.util.concurrent.ThreadPoolExecutor
import java.util.concurrent.TimeUnit
import java.util.concurrent.TimeoutException

/** Process-wide bound: Android's blocking DNS may ignore interruption. */
internal class BoundedDnsResolver(
    workers: Int = 2,
    queueSize: Int = 16,
    private val lookup: (String) -> InetAddress = { InetAddress.getByName(it) },
) {
    private val pool = ThreadPoolExecutor(workers, workers, 0, TimeUnit.MILLISECONDS,
        ArrayBlockingQueue(queueSize), { task ->
            Thread(task, "tandem-dns").apply { isDaemon = true }
        }, ThreadPoolExecutor.AbortPolicy())

    fun resolve(host: String, timeoutMs: Long): InetAddress {
        // Valid numeric literals do not need a DNS worker and remain usable
        // even if all platform resolver calls are stuck.
        val parts = host.split('.')
        val ipv4 = parts.size == 4 && parts.all {
            it.isNotEmpty() && it.length <= 3 && it.all { c -> c in '0'..'9' } &&
                (it.toIntOrNull() ?: 256) <= 255
        }
        if (ipv4 || ':' in host) return InetAddress.getByName(host)
        val task = try { pool.submit<InetAddress> { lookup(host) } }
        catch (e: RejectedExecutionException) { throw IOException("DNS resolver busy", e) }
        try {
            return task.get(timeoutMs, TimeUnit.MILLISECONDS)
        } catch (e: TimeoutException) {
            throw IOException("DNS lookup timed out", e)
        } catch (e: ExecutionException) {
            throw IOException("DNS lookup failed", e.cause ?: e)
        } catch (e: InterruptedException) {
            Thread.currentThread().interrupt()
            throw IOException("DNS lookup cancelled", e)
        } finally {
            task.cancel(true)
            (task as? Runnable)?.let { pool.remove(it) }
        }
    }

    internal fun shutdownForTest() = pool.shutdownNow()
}

internal object SharedDnsResolver {
    val instance = BoundedDnsResolver()
}
