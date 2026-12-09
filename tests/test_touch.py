import sys
import unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'linux'))
import phone_input as p
import uinput_touch as u


class Surface:
    def __init__(self): self.fail = None; self.active = set(); self.recoveries = 0
    def down(self, slot, x, y):
        self.active.add(slot)
        if self.fail == 'down': raise OSError('uncertain write')
    def up(self, slot):
        if self.fail == 'up': raise OSError('uncertain write')
        self.active.discard(slot)
    def move(self, slot, x, y): pass
    def recover(self): self.recoveries += 1; self.active.clear(); self.fail = None


class TouchTests(unittest.TestCase):
    def test_failed_down_and_up_reset_all_slots_and_recover(self):
        surface = Surface(); router = p.TouchRouter(surface, 2); a, b = object(), object()
        surface.fail = 'down'
        with self.assertRaises(OSError): router.handle(a, p.TOUCH_DOWN, 0, .5, .5)
        self.assertEqual(router._free_slots, [0, 1])
        router.handle(a, p.TOUCH_DOWN, 0, .5, .5)
        router.handle(b, p.TOUCH_DOWN, 0, .5, .5)
        router.handle(a, p.TOUCH_DOWN, 1, .5, .5)
        self.assertEqual(len(router._slot_of), 2)
        surface.fail = 'up'
        with self.assertRaises(OSError): router.handle(a, p.TOUCH_UP, 0, 0, 0)
        self.assertEqual(router._free_slots, [0, 1])
        self.assertFalse(surface.active)
        router.handle(b, p.TOUCH_DOWN, 0, .5, .5)
        self.assertEqual(len(router._slot_of), 1)

    def test_partial_write_continues_only_at_event_boundary(self):
        device = object.__new__(u.VirtualTouchscreen); device._fd = 42
        writes = []
        def write(fd, data):
            writes.append(len(data)); return u.INPUT_EVENT.size if len(writes) == 1 else len(data)
        with mock.patch.object(u.os, 'write', side_effect=write):
            device._emit([(u.EV_KEY, u.BTN_TOUCH, 1)])
        self.assertEqual(writes, [2 * u.INPUT_EVENT.size, u.INPUT_EVENT.size])
        with mock.patch.object(u.os, 'write', return_value=1):
            with self.assertRaises(OSError): device._emit([(u.EV_KEY, u.BTN_TOUCH, 1)])

class DeviceRecoveryTests(unittest.TestCase):
    def test_recovery_closes_old_device_before_recreate_and_cools_down(self):
        import threading
        device = object.__new__(u.VirtualTouchscreen)
        device._device_lock = threading.RLock()
        device._fd = 10; device._name = 'test'; device.state = 'READY'
        device._retry_after = 0.0; device._active_slots = {0, 1}
        calls = []
        def close(fd): calls.append(('close', fd))
        def open_device(*args):
            calls.append(('open', None)); raise OSError('device unavailable')
        with mock.patch.object(u.fcntl, 'ioctl', side_effect=lambda fd, op: calls.append(('destroy', fd))), \
             mock.patch.object(u.os, 'close', side_effect=close), \
             mock.patch.object(u.os, 'open', side_effect=open_device):
            with self.assertRaises(OSError): device.recover()
            self.assertEqual(device.state, 'UNAVAILABLE')
            self.assertEqual(device._active_slots, set())
            self.assertEqual(calls, [('destroy', 10), ('close', 10), ('open', None)])
            with self.assertRaisesRegex(OSError, 'cooling down'): device.recover()
            self.assertEqual(len(calls), 3)

    def test_close_does_not_destroy_device_while_another_thread_owns_it(self):
        import threading
        device = object.__new__(u.VirtualTouchscreen)
        device._device_lock = threading.RLock()
        ready, release = threading.Event(), threading.Event()
        def hold():
            with device._device_lock:
                ready.set(); release.wait(3)
        thread = threading.Thread(target=hold); thread.start()
        self.assertTrue(ready.wait(1))
        try:
            with self.assertRaises(TimeoutError): device.close()
        finally:
            release.set(); thread.join(2)


class GnomeAsyncTests(unittest.TestCase):
    class Worker:
        def __init__(self, *args): self.queued = []; self.stopped = False
        def run(self, fn): self.queued.append(fn)
        def flush(self):
            while self.queued: self.queued.pop(0)()
        def stop(self): self.stopped = True

    class Bus:
        def __init__(self): self.calls = []
        def call(self, *args): self.calls.append(args)
        def call_finish(self, result):
            if isinstance(result, Exception): raise result
            return result
        def reply(self, index, result=None):
            args = self.calls[index]; args[-2](self, result, args[-1])

    def setUp(self):
        from types import SimpleNamespace
        from backends import gnome
        self.gnome = gnome; self.bus = self.Bus()
        self.patches = [mock.patch.object(gnome, '_DBusWorker', self.Worker),
            mock.patch.object(gnome, 'GLib', SimpleNamespace(Variant=lambda signature, values: values)),
            mock.patch.object(gnome, 'Gio', SimpleNamespace(DBusCallFlags=SimpleNamespace(NO_AUTO_START=0)))]
        for patch in self.patches: patch.start()
        self.device = gnome.MutterTouchscreen(self.bus, '/session', '/stream', 100, 100)
        self.errors = []; self.device.set_failure_handler(self.errors.append)

    def tearDown(self):
        self.device.close()
        for patch in reversed(self.patches): patch.stop()

    def test_invalidation_before_submission_fences_queued_work(self):
        self.device.down(0, .5, .5)
        self.device.invalidate_generation()
        self.device._worker.flush()
        self.assertEqual(self.bus.calls, [])
        self.assertFalse(self.device.available)
        self.assertEqual(self.device.state, 'STATE_UNCERTAIN')
        self.assertEqual(len(self.errors), 1)

    def test_invalidation_after_submission_ignores_late_acknowledgement(self):
        self.device.down(0, .5, .5); self.device._worker.flush()
        self.assertEqual(len(self.bus.calls), 1)
        self.device.invalidate_generation()
        self.bus.reply(0)
        self.assertEqual(self.device.state, 'STATE_UNCERTAIN')
        self.assertEqual(self.device.last_request_state, 'CANCEL_REQUESTED')
        self.device.down(1, .2, .2); self.device._worker.flush()
        self.assertEqual(len(self.bus.calls), 1)

    def test_async_timeout_and_disconnection_quarantine(self):
        self.device.down(0, .5, .5); self.device._worker.flush()
        self.bus.reply(0, TimeoutError('D-Bus timeout'))
        self.assertFalse(self.device.available)
        self.assertEqual(self.device._requests, {})
        self.assertEqual(len(self.errors), 1)
        self.device.invalidate_generation()
        self.assertEqual(len(self.errors), 1)

    def test_multiple_contacts_clear_locally_and_close_fences_callbacks(self):
        self.device.down(0, .1, .1); self.device.down(1, .9, .9)
        self.device._worker.flush(); self.assertEqual(len(self.bus.calls), 2)
        self.device.close()
        self.assertEqual(self.device._active_slots, set())
        self.bus.reply(0); self.bus.reply(1, OSError('disconnected'))
        self.assertEqual(self.device.state, 'CLOSED_LOCAL')
        self.assertFalse(self.device.available)

    def test_successful_ack_and_idle_reset_do_not_disable_input(self):
        self.device.down(0, .5, .5); self.device._worker.flush(); self.bus.reply(0)
        self.device.up(0); self.device._worker.flush(); self.bus.reply(1)
        self.device.invalidate_generation()
        self.assertTrue(self.device.available)
        self.device.down(1, .1, .1); self.device._worker.flush()
        self.assertEqual(len(self.bus.calls), 3)

    def test_reset_between_local_up_and_queue_is_quarantined(self):
        import threading
        self.device.down(0, .5, .5); self.device._worker.flush(); self.bus.reply(0)
        waiting, resume = threading.Event(), threading.Event()
        queue = self.device._queue
        def paused(operation):
            waiting.set(); resume.wait(2)
            return queue(operation)
        self.device._queue = paused
        thread = threading.Thread(target=lambda: self.device.up(0))
        thread.start()
        try:
            self.assertTrue(waiting.wait(2))
            self.device.invalidate_generation()
        finally:
            resume.set(); thread.join(2)
        self.device._worker.flush()
        self.assertFalse(self.device.available)
        self.assertEqual(len(self.bus.calls), 1)

    def test_watchdog_handles_missing_callback(self):
        self.device.REPLY_DEADLINE = .01
        self.device.down(0, .5, .5); self.device._worker.flush()
        import time
        deadline = time.monotonic() + 2
        while self.device.available and time.monotonic() < deadline:
            time.sleep(.02)
        self.assertFalse(self.device.available)
        self.assertEqual(self.device.state, 'STATE_UNCERTAIN')
        self.bus.reply(0)
        self.assertEqual(self.device.state, 'STATE_UNCERTAIN')

    def test_excess_queued_events_fail_closed(self):
        self.device.MAX_QUEUED = 2
        self.device.down(0, .5, .5)
        self.device.move(0, .4, .4)
        self.device.move(0, .3, .3)
        self.assertFalse(self.device.available)
        self.device._worker.flush()
        self.assertEqual(self.bus.calls, [])

    def test_key_change_quarantines_surface_before_new_generation(self):
        import secure_link, tandemd
        gate = object.__new__(secure_link.Gatekeeper)
        gate._admitted_key = 'old'; gate._generation = 9
        gate.current_key = lambda: 'new'
        manager = p.PhoneInput(self.device)
        broadcaster = tandemd.Broadcaster(phone_input=manager)
        try:
            self.device.down(0, .5, .5); self.device._worker.flush()
            self.assertTrue(gate._refresh_locked(broadcaster))
            self.assertEqual(gate._generation, 10)
            self.assertEqual(self.device.state, 'STATE_UNCERTAIN')
            self.bus.reply(0)
            self.assertFalse(self.device.available)
        finally:
            manager.close()

    def test_fresh_surface_after_local_close_uses_fresh_epoch(self):
        self.device.down(0, .5, .5); self.device._worker.flush()
        self.device.invalidate_generation(); self.device.close()
        fresh = self.gnome.MutterTouchscreen(self.bus, '/new-session', '/new-stream', 100, 100)
        try:
            fresh.down(0, .1, .1); fresh._worker.flush()
            self.assertTrue(fresh.available)
            self.bus.reply(0)  # late callback belongs to old, closed surface
            self.assertTrue(fresh.available)
            self.assertEqual(fresh.state, 'REQUEST_IN_FLIGHT')
        finally:
            fresh.close()

    def test_failed_surface_reports_touch_disabled(self):
        from types import SimpleNamespace
        client = SimpleNamespace(alive=True, addr=('test', 1))
        # SimpleNamespace is not hashable: use a mock client instead.
        client = mock.Mock(); client.alive = True; client.addr = ('test', 1)
        manager = p.PhoneInput(self.device)
        try:
            manager.on_admitted(client)
            self.device.down(0, .5, .5); self.device._worker.flush()
            self.bus.reply(0, OSError('disconnected'))
            self.assertNotIn(client, manager._authorized)
            self.assertIn(b'"touch": false', client.send_message.call_args.args[1])
            self.assertEqual(manager.router._slot_of, {})
            manager.router.handle(client, p.TOUCH_DOWN, 0, .5, .5)
            self.assertEqual(manager.router._slot_of, {})
            next_client = mock.Mock(); next_client.alive = True; next_client.addr = ('other', 2)
            manager.on_admitted(next_client)
            self.assertNotIn(next_client, manager._authorized)
            self.assertIn(b'"touch": false', next_client.send_message.call_args.args[1])
        finally:
            manager.close()
