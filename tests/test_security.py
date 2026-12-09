import json
import os
import socket
import ssl
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'linux'))
import secure_link as s


class Broadcaster:
    def __init__(self):
        self.clients = []
        self.closed = 0
    def close_all(self):
        self.clients.clear()
        self.closed += 1
    def add(self, sock, addr, guard=None):
        self.clients.append(sock)


class PairingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.key = os.path.join(cls.temp.name, 'pairing-key')
        cert, key = s.ensure_certificate(os.path.join(cls.temp.name, 'tls'))
        cls.gate = s.Gatekeeper(cls.key, cert, key)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_paused_stale_admission_is_rejected(self):
        broadcaster = Broadcaster()
        _, generation = self.gate.snapshot(broadcaster)
        ready, proceed = threading.Event(), threading.Event()
        peer, sock = socket.socketpair()
        result = []
        def worker():
            ready.set()
            proceed.wait(2)
            result.append(self.gate.admit_if_current(broadcaster, generation, sock, ('local', 1)))
        thread = threading.Thread(target=worker)
        thread.start()
        self.assertTrue(ready.wait(2))
        s.reset_pairing_key(self.key)
        self.gate.revoke_changed(broadcaster)
        proceed.set(); thread.join(2)
        self.assertEqual(result, [False])
        self.assertEqual(broadcaster.clients, [])
        self.assertEqual(sock.fileno(), -1)
        peer.close()

    def test_existing_client_closed_and_new_generation_admitted(self):
        broadcaster = Broadcaster()
        _, gen = self.gate.snapshot(broadcaster)
        a, b = socket.socketpair()
        self.assertTrue(self.gate.admit_if_current(broadcaster, gen, a, ('local', 1)))
        s.reset_pairing_key(self.key)
        self.assertTrue(self.gate.revoke_changed(broadcaster))
        self.assertEqual(broadcaster.clients, [])
        self.assertGreater(self.gate.snapshot(broadcaster)[1], gen)
        a.close(); b.close()

    def exchange(self, wrong=False):
        broadcaster = Broadcaster()
        key, _ = self.gate.snapshot(broadcaster)
        server, client = socket.socketpair()
        errors = []
        def handshake():
            try:
                tls, _ = self.gate.handshake(server, key)
                tls.close()
            except Exception as e:
                errors.append(e)
        thread = threading.Thread(target=handshake); thread.start()
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.check_hostname = False; context.verify_mode = ssl.CERT_NONE
        tls = context.wrap_socket(client, server_hostname='test')
        deadline = time.monotonic() + 3
        nc = bytes(range(32))
        def send(tag, obj): s.write_frame(tls, tag, json.dumps(obj).encode())
        send(s.FRAME_HELLO, {'v': 2, 'nonce': s.b64url(nc)})
        tag, challenge = s.read_json_frame(tls, deadline)
        self.assertEqual(tag, s.FRAME_CHALLENGE)
        ns = s.b64url_decode(challenge['nonce'])
        proof = s.client_proof('0' * 20 if wrong else key, self.gate.fingerprint, nc, ns)
        send(s.FRAME_AUTH, {'proof': s.b64url(proof)})
        tag, response = s.read_json_frame(tls, deadline)
        if not wrong:
            self.assertEqual(s.b64url_decode(response['proof']),
                             s.server_proof(key, self.gate.fingerprint, nc, ns))
        tls.close(); thread.join(3)
        self.assertFalse(thread.is_alive())
        return tag, errors

    def test_valid_authentication(self):
        self.assertEqual(self.exchange()[0], s.FRAME_OK)

    def test_wrong_authentication(self):
        tag, errors = self.exchange(wrong=True)
        self.assertEqual(tag, s.FRAME_DENY)
        self.assertIsInstance(errors[0], s.AuthError)

    def test_replay_proof_changes_with_nonce(self):
        key = '0123456789abcdefghjk'
        fp, nc = bytes(32), bytes(range(32))
        self.assertNotEqual(s.client_proof(key, fp, nc, bytes(32)),
                            s.client_proof(key, fp, nc, bytes([1])*32))

    def test_oversized_and_truncated_frames(self):
        for payload in (b'HELO' + (1025).to_bytes(4, 'big'), b'HELO\x00\x00'):
            a, b = socket.socketpair()
            b.sendall(payload); b.close()
            with self.assertRaises((s.AuthError, OSError)):
                s.read_json_frame(a, time.monotonic() + 1)
            a.close()

    def test_read_deadline(self):
        a, b = socket.socketpair()
        try:
            with self.assertRaises((s.AuthError, OSError)):
                s.read_json_frame(a, time.monotonic() + .03)
        finally:
            a.close(); b.close()

    def test_authenticated_handshake_paused_before_admission(self):
        broadcaster = Broadcaster()
        key, generation = self.gate.snapshot(broadcaster)
        server, client = socket.socketpair()
        authenticated, proceed = threading.Event(), threading.Event()
        result = []
        def server_thread():
            tls, _ = self.gate.handshake(server, key)
            authenticated.set()
            proceed.wait(2)
            result.append(self.gate.admit_if_current(broadcaster, generation, tls, ('local', 1)))
        thread = threading.Thread(target=server_thread); thread.start()
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.check_hostname = False; context.verify_mode = ssl.CERT_NONE
        tls = context.wrap_socket(client, server_hostname='test')
        nc = bytes(range(32)); deadline = time.monotonic() + 2
        s.write_frame(tls, s.FRAME_HELLO, json.dumps({'v': 2, 'nonce': s.b64url(nc)}).encode())
        _, challenge = s.read_json_frame(tls, deadline)
        ns = s.b64url_decode(challenge['nonce'])
        proof = s.client_proof(key, self.gate.fingerprint, nc, ns)
        s.write_frame(tls, s.FRAME_AUTH, json.dumps({'proof': s.b64url(proof)}).encode())
        self.assertEqual(s.read_json_frame(tls, deadline)[0], s.FRAME_OK)
        self.assertTrue(authenticated.wait(2))
        s.reset_pairing_key(self.key)
        self.gate.revoke_changed(broadcaster)
        proceed.set(); thread.join(2)
        self.assertEqual(result, [False]); self.assertEqual(broadcaster.clients, [])
        tls.close()

    def test_disconnect_before_tls_is_abandoned(self):
        server, client = socket.socketpair()
        client.close()
        try:
            with self.assertRaises(s.Abandoned):
                self.gate.handshake(server, self.gate.current_key())
        finally:
            server.close()

    def test_revocation_serializes_protected_operations(self):
        broadcaster = Broadcaster()
        _, generation = self.gate.snapshot(broadcaster)
        started, release, revoked = threading.Event(), threading.Event(), threading.Event()
        performed = []
        def operation():
            started.set(); release.wait(2); performed.append('old operation')
        worker = threading.Thread(target=lambda: self.gate.run_if_current(generation, operation))
        worker.start(); self.assertTrue(started.wait(2))
        s.reset_pairing_key(self.key)
        revoker = threading.Thread(target=lambda: (self.gate.revoke_changed(broadcaster), revoked.set()))
        revoker.start()
        self.assertFalse(revoked.wait(.05))
        release.set(); worker.join(2); revoker.join(2)
        self.assertTrue(revoked.is_set())
        allowed, _ = self.gate.run_if_current(generation, lambda: performed.append('late operation'))
        self.assertFalse(allowed)
        self.assertEqual(performed, ['old operation'])

    def test_revoked_client_dispatch_is_blocked(self):
        import tandemd
        broadcaster = Broadcaster(); _, generation = self.gate.snapshot(broadcaster)
        client = object.__new__(tandemd.Client)
        client._guard = lambda op: self.gate.run_if_current(generation, op)
        client._rx_window = time.monotonic(); client._rx_frames = 0
        client.addr = ('test', 1); received = []
        client._on_message = lambda *args: received.append(args)
        s.reset_pairing_key(self.key); self.gate.revoke_changed(broadcaster)
        self.assertFalse(client._dispatch(bytearray(b'TUCH\x00\x00\x00\x00')))
        self.assertEqual(received, [])

    def test_queued_touch_is_not_injected_after_generation_change(self):
        import phone_input
        broadcaster = Broadcaster(); _, generation = self.gate.snapshot(broadcaster)
        pending, resume = threading.Event(), threading.Event()
        class Client:
            def protected(inner, operation):
                pending.set(); resume.wait(2)
                return self.gate.run_if_current(generation, operation)
        class Router:
            def __init__(inner): inner.events = []
            def handle(inner, *event): inner.events.append(event)
            def client_gone(inner, client): pass
        router = Router(); worker = phone_input.InputWorker(router)
        try:
            worker.submit(Client(), phone_input.TOUCH_DOWN, 0, .5, .5)
            self.assertTrue(pending.wait(2))
            s.reset_pairing_key(self.key); self.gate.revoke_changed(broadcaster)
            resume.set()
            worker.close(timeout=2)
            self.assertEqual(router.events, [])
        finally:
            resume.set(); worker.close()

    def test_external_key_replacement_wakes_watcher(self):
        broadcaster = Broadcaster(); self.gate.snapshot(broadcaster)
        stop, changed = threading.Event(), threading.Event()
        def refresh():
            if self.gate.revoke_changed(broadcaster): changed.set()
        if not s.start_key_watcher(self.key, stop, refresh):
            self.skipTest('inotify unavailable')
        try:
            replacement = self.key + '.external'
            Path(replacement).write_text(s.new_pairing_key() + '\n')
            os.replace(replacement, self.key)
            self.assertTrue(changed.wait(2))
        finally:
            stop.set()

    def test_handshake_slots_limits(self):
        slots = s.HandshakeSlots(total=2, per_host=1, reserve=0)
        one = slots.acquire('192.0.2.1')
        self.assertIsNone(slots.acquire('192.0.2.1'))
        two = slots.acquire('192.0.2.2')
        self.assertIsNone(slots.acquire('192.0.2.3'))
        slots.release(one); slots.release(two)
        self.assertIsNotNone(slots.acquire('192.0.2.3'))

class SharedVectorTests(unittest.TestCase):
    def test_proofs_match_android_fixture(self):
        path = Path(__file__).resolve().parents[1] / 'android/app/src/test/resources/protocol-v2.properties'
        p = dict(line.split('=', 1) for line in path.read_text().splitlines())
        args = (p['key'], bytes.fromhex(p['fingerprint']), bytes.fromhex(p['clientNonce']), bytes.fromhex(p['serverNonce']))
        self.assertEqual(s.client_proof(*args).hex(), p['clientProof'])
        self.assertEqual(s.server_proof(*args).hex(), p['serverProof'])
