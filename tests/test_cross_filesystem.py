"""Exercise the installer's actual rename function across two disposable filesystems."""
import errno
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CrossFilesystemRenameTests(unittest.TestCase):
    def test_cross_filesystem_rename_refuses_without_copying(self):
        shm = Path('/dev/shm')
        if not shm.is_dir() or not os.access(shm, os.W_OK):
            self.skipTest('writable /dev/shm is unavailable')
        with tempfile.TemporaryDirectory(prefix='tandem-crossfs-') as source_dir, \
             tempfile.TemporaryDirectory(prefix='tandem-crossfs-', dir=shm) as dest_dir:
            if os.stat(source_dir).st_dev == os.stat(dest_dir).st_dev:
                self.skipTest('temporary directories are on the same filesystem')
            source = Path(source_dir) / 'source'; source.mkdir()
            (source / 'marker').write_text('preserved')
            destination = Path(dest_dir) / 'destination'
            script = (ROOT / 'install.sh').read_text()
            body = script.split('rename_tree() {', 1)[1].split('\n}\n', 1)[0]
            command = 'rename_tree() {' + body + '\n}\nrename_tree "$1" "$2"'
            result = subprocess.run(['bash', '-c', command, 'rename-test', str(source), str(destination)],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0, result.stderr)
            self.assertIn(f'[Errno {errno.EXDEV}]', result.stderr)
            self.assertEqual((source / 'marker').read_text(), 'preserved')
            self.assertFalse(destination.exists())
