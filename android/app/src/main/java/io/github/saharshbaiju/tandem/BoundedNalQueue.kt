package io.github.saharshbaiju.tandem

import java.util.ArrayDeque

/** Queue and byte accounting share one monitor, including during resync. */
internal class BoundedNalQueue<T>(private val limit: Long, private val sizeOf: (T) -> Int) {
    // The byte cap alone would not bound a stream of zero-length NALs.
    private val maxItems = 8192
    private val items = ArrayDeque<T>()
    private var bytes = 0L

    @Synchronized fun offer(item: T): Boolean {
        val size = sizeOf(item)
        require(size >= 0)
        if (items.size >= maxItems || size.toLong() > limit - bytes) return false
        items.addLast(item)
        bytes += size
        (this as java.lang.Object).notifyAll()
        return true
    }

    /** Atomically drop the old queue on overflow and install a resync marker. */
    @Synchronized fun offerOrReset(item: T, marker: T): Boolean {
        if (offer(item)) return true
        replaceWith(marker)
        return false
    }

    @Synchronized fun replaceWith(item: T) {
        val size = sizeOf(item)
        require(size >= 0 && size.toLong() <= limit)
        items.clear()
        items.addLast(item)
        bytes = size.toLong()
        (this as java.lang.Object).notifyAll()
    }

    @Synchronized fun clear() {
        items.clear()
        bytes = 0
    }

    @Synchronized fun poll(timeoutMs: Long): T? {
        val deadline = System.nanoTime() + timeoutMs * 1_000_000
        while (items.isEmpty()) {
            val remaining = deadline - System.nanoTime()
            if (remaining <= 0) return null
            val ms = remaining / 1_000_000
            val ns = (remaining % 1_000_000).toInt()
            (this as java.lang.Object).wait(ms, ns)
        }
        val item = items.removeFirst()
        bytes -= sizeOf(item)
        return item
    }

    @Synchronized fun snapshot(): Pair<Long, List<T>> = bytes to items.toList()
}
