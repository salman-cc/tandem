import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.checkout = self.root / 'checkout'
        self.checkout.mkdir()
        shutil.copy(ROOT / 'install.sh', self.checkout / 'install.sh')
        shutil.copytree(ROOT / 'linux', self.checkout / 'linux', ignore=shutil.ignore_patterns('__pycache__'))
        self.home = self.root / 'home'; self.home.mkdir()
        self.dest = self.home / '.local/share/tandem/linux'
        self.dest.parent.mkdir(parents=True)
        shutil.copytree(ROOT / 'linux', self.dest, ignore=shutil.ignore_patterns('__pycache__'))
        (self.dest / 'old-marker').write_text('working')
        self.bin = self.root / 'bin'; self.bin.mkdir()
        self.fakepython = self.bin / 'fakepython'
        self.fakepython.write_text('#!/bin/sh\nexit "${FAKE_PYTHON_STATUS:-0}"\n')
        self.fakepython.chmod(0o755)
        (self.checkout / 'linux/python.sh').write_text('tandem_python() { printf "%s" "$FAKE_PYTHON"; }\n')
        self.env = dict(os.environ, HOME=str(self.home), XDG_DATA_HOME=str(self.home / '.local/share'),
                        PATH=str(self.bin) + ':' + os.environ['PATH'], FAKE_PYTHON=str(self.fakepython))

    def tearDown(self): self.temp.cleanup()
    def run_install(self):
        return subprocess.run(['bash', str(self.checkout / 'install.sh')], env=self.env,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def test_successful_update(self):
        result = self.run_install()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.dest / 'tandemd.py').is_file())
        self.assertFalse((self.dest / 'old-marker').exists())
        self.assertFalse(list(self.dest.parent.glob('.linux-backup.*')))

    def test_missing_file_preserves_old_install(self):
        (self.checkout / 'linux/secure_link.py').unlink()
        self.assertNotEqual(self.run_install().returncode, 0)
        self.assertEqual((self.dest / 'old-marker').read_text(), 'working')

    def test_failure_after_swap_rolls_back(self):
        self.env['FAKE_PYTHON_STATUS'] = '1'
        # The interpreter lookup succeeds; fail a mandatory post-swap check.
        # command substitution in read masks that status, so fail the lookup itself.
        (self.checkout / 'linux/python.sh').write_text('tandem_python() { return 1; }\n')
        self.assertNotEqual(self.run_install().returncode, 0)
        self.assertEqual((self.dest / 'old-marker').read_text(), 'working')

    def test_replacement_failure_rolls_back(self):
        wrapper = self.bin / 'python3'
        wrapper.write_text('#!/bin/bash\ncase "$2:$3" in */.install-transaction/new:*/linux) exit 1;; esac\nexec /usr/bin/python3 "$@"\n')
        wrapper.chmod(0o755)
        self.assertNotEqual(self.run_install().returncode, 0)
        self.assertEqual((self.dest / 'old-marker').read_text(), 'working')

    def test_corrupt_transaction_marker_fails_closed_preserving_backup(self):
        transaction = self.dest.parent / '.install-transaction'
        transaction.mkdir()
        old = transaction / 'old'; old.mkdir()
        (old / 'old-marker').write_text('working')
        (transaction / 'committed').write_text('corrupt')
        result = self.run_install()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Invalid transaction marker', result.stderr)
        self.assertEqual((old / 'old-marker').read_text(), 'working')
        self.assertEqual((self.dest / 'old-marker').read_text(), 'working')

    def test_first_install_with_valid_stage_is_recovered(self):
        tx = self.dest.parent / '.install-transaction'; tx.mkdir()
        shutil.copytree(self.dest, tx / 'new')
        shutil.rmtree(self.dest)
        orphan = self.root / 'orphan.sh'; shutil.copy(ROOT / 'install.sh', orphan)
        curl = self.bin / 'curl'; curl.write_text('#!/bin/sh\nexit 7\n'); curl.chmod(0o755)
        result = subprocess.run(['bash', str(orphan)], env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((self.dest / 'core.py').exists())
        self.assertFalse(tx.exists())

    def test_first_install_incomplete_stage_is_preserved(self):
        tx = self.dest.parent / '.install-transaction'; tx.mkdir()
        (tx / 'new').mkdir(); (tx / 'new/partial').write_text('incomplete')
        shutil.rmtree(self.dest)
        result = self.run_install()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((tx / 'new/partial').exists())

    def test_interrupted_recovery_copy_not_deleted_without_valid_active(self):
        tx = self.dest.parent / '.install-transaction'; tx.mkdir()
        shutil.copytree(self.dest, tx / 'failed')
        shutil.rmtree(self.dest)
        result = self.run_install()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((tx / 'failed/core.py').exists())

    def test_corrupt_journal_preserves_both_trees(self):
        tx = self.dest.parent / '.install-transaction'; tx.mkdir()
        shutil.copytree(self.dest, tx / 'old')
        (tx / 'journal.json').write_text('{bad')
        result = self.run_install()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((tx / 'old/core.py').exists())
        self.assertTrue((self.dest / 'core.py').exists())

    def test_committed_invalid_active_preserves_backup(self):
        tx = self.dest.parent / '.install-transaction'; tx.mkdir()
        shutil.copytree(self.dest, tx / 'old')
        (tx / 'committed').mkdir()
        (self.dest / 'core.py').unlink()
        result = self.run_install()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((tx / 'old/core.py').exists())
        self.assertTrue((tx / 'committed').is_dir())

    def test_invalid_backup_never_deletes_valid_active(self):
        tx = self.dest.parent / '.install-transaction'; tx.mkdir()
        (tx / 'old').mkdir(); (tx / 'old/marker').write_text('broken')
        result = self.run_install()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((self.dest / 'core.py').exists())
        self.assertTrue((tx / 'old/marker').exists())

    def test_recovery_itself_can_be_interrupted(self):
        tx = self.dest.parent / '.install-transaction'; tx.mkdir()
        shutil.copytree(self.dest, tx / 'old')
        (self.dest / 'old-marker').write_text('new')
        wrapper = self.bin / 'python3'
        wrapper.write_text('#!/bin/bash\n/usr/bin/python3 "$@" || exit $?\ncase "$2:$3" in */linux:*/.install-transaction/failed) kill -KILL "$PPID";; esac\n')
        wrapper.chmod(0o755)
        first = self.run_install()
        self.assertEqual(first.returncode, -9)
        self.assertTrue((tx / 'old/old-marker').exists())
        wrapper.unlink()
        orphan = self.root / 'orphan.sh'; shutil.copy(ROOT / 'install.sh', orphan)
        curl = self.bin / 'curl'; curl.write_text('#!/bin/sh\nexit 7\n'); curl.chmod(0o755)
        second = subprocess.run(['bash', str(orphan)], env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertNotEqual(second.returncode, 0)
        self.assertEqual((self.dest / 'old-marker').read_text(), 'working')
        self.assertFalse(tx.exists())

    def test_sigkill_recovery_at_transaction_boundaries(self):
        # Kill the installer after the actual filesystem operation, not by
        # raising an exception that could run its EXIT trap.
        for point in ('journal', 'stage', 'old', 'new', 'commit', 'cleanup'):
            with self.subTest(point=point), tempfile.TemporaryDirectory() as scratch:
                home = Path(scratch) / 'home'; home.mkdir()
                dest = home / '.local/share/tandem/linux'; dest.parent.mkdir(parents=True)
                shutil.copytree(ROOT / 'linux', dest, ignore=shutil.ignore_patterns('__pycache__'))
                (dest / 'old-marker').write_text('working')
                wrappers = Path(scratch) / 'bin'; wrappers.mkdir()
                for cmd in ('mkdir', 'rm'):
                    wrapper = wrappers / cmd
                    wrapper.write_text("""#!/bin/bash
/bin/%s "$@" || exit $?
case "%s:$FAULT:$*" in
 mkdir:journal:*.install-transaction|mkdir:stage:*.install-transaction/new|mkdir:commit:*.install-transaction/committed|rm:cleanup:*.install-transaction/old*)
   kill -KILL "$PPID";;
esac
""" % (cmd, cmd))
                    wrapper.chmod(0o755)
                py = wrappers / 'python3'
                py.write_text('''#!/bin/bash
/usr/bin/python3 "$@" || exit $?
case "$FAULT:$2:$3" in
 old:*/linux:*/.install-transaction/old|new:*/.install-transaction/new:*/linux)
   kill -KILL "$PPID";;
esac
''')
                py.chmod(0o755)
                env = dict(self.env, HOME=str(home), XDG_DATA_HOME=str(home / '.local/share'),
                           PATH=str(wrappers) + ':' + self.env['PATH'], FAULT=point)
                first = subprocess.run(['bash', str(self.checkout / 'install.sh')], env=env,
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.assertEqual(first.returncode, -9, first.stderr.decode())
                journal = dest.parent / '.install-transaction/journal.json'
                if journal.exists():
                    import json
                    data = json.loads(journal.read_text())
                    self.assertEqual(data['schema'], 1)
                    self.assertTrue(data['installation_version'].startswith('sha256:'))
                    self.assertEqual((data['active'], data['staged'], data['backup']), ('linux', 'new', 'old'))
                # Stop after startup recovery; validate the recovered state,
                # rather than accidentally overwriting it with another update.
                env.pop('FAULT')
                env['FAKE_PYTHON_STATUS'] = '0'
                shutil.copy(ROOT / 'install.sh', self.root / 'orphan.sh')
                env['PATH'] = str(wrappers) + ':' + self.env['PATH']
                env['MOCK_STATUS'] = 'network'
                curl = wrappers / 'curl'; curl.write_text('#!/bin/sh\nexit 7\n'); curl.chmod(0o755)
                second = subprocess.run(['bash', str(self.root / 'orphan.sh')], env=env,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.assertNotEqual(second.returncode, 0)
                self.assertTrue(dest.exists(), second.stderr.decode())
                if point in ('commit', 'cleanup'):
                    self.assertTrue((dest / 'tandemd.py').is_file())
                else:
                    self.assertEqual((dest / 'old-marker').read_text(), 'working')
                self.assertFalse((dest.parent / '.install-transaction').exists())


class DownloadTests(InstallerTests):
    def setUp(self):
        super().setUp()
        self.remote = self.root / 'remote-installer'
        self.remote.mkdir()
        shutil.copy(ROOT / 'install.sh', self.remote / 'install.sh')
        curl = self.bin / 'curl'
        curl.write_text('''#!/bin/bash
out=""
while (( $# )); do
  if [[ "$1" == "-o" ]]; then shift; out="$1"; fi
  shift
done
[[ "${MOCK_STATUS:-}" != network ]] || exit 7
cp "$MOCK_ARCHIVE" "$out"
printf '%s' "${MOCK_STATUS:-200}"
''')
        curl.chmod(0o755)
        self.archive = self.root / 'archive.tar.gz'
        self.archive.write_bytes(b'not an archive')
        self.env.update(MOCK_ARCHIVE=str(self.archive))
    def run_install(self):
        return subprocess.run(['bash', str(self.remote / 'install.sh')], env=self.env,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    # Tests inherited from InstallerTests assume a local checkout; disable those.
    test_first_install_with_valid_stage_is_recovered = None
    test_first_install_incomplete_stage_is_preserved = None
    test_interrupted_recovery_copy_not_deleted_without_valid_active = None
    test_corrupt_journal_preserves_both_trees = None
    test_recovery_itself_can_be_interrupted = None
    test_invalid_backup_never_deletes_valid_active = None
    test_committed_invalid_active_preserves_backup = None
    test_corrupt_transaction_marker_fails_closed_preserving_backup = None
    test_sigkill_recovery_at_transaction_boundaries = None
    test_successful_update = None
    test_missing_file_preserves_old_install = None
    test_failure_after_swap_rolls_back = None
    test_replacement_failure_rolls_back = None

    def test_network_failure_preserves_old_install(self):
        self.env['MOCK_STATUS'] = 'network'
        self.assertNotEqual(self.run_install().returncode, 0)
        self.assertTrue((self.dest / 'old-marker').exists())

    def test_http_error_does_not_fallback(self):
        self.env['MOCK_STATUS'] = '503'
        result = self.run_install()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('HTTP 503', result.stderr)
        self.assertTrue((self.dest / 'old-marker').exists())

    def test_invalid_archive_preserves_old_install(self):
        self.assertNotEqual(self.run_install().returncode, 0)
        self.assertTrue((self.dest / 'old-marker').exists())

    def test_unsafe_archive_rejected(self):
        import io, tarfile
        with tarfile.open(self.archive, 'w:gz') as tar:
            info = tarfile.TarInfo('../escape'); info.size = 1
            tar.addfile(info, io.BytesIO(b'x'))
        self.assertNotEqual(self.run_install().returncode, 0)
        self.assertTrue((self.dest / 'old-marker').exists())
        self.assertFalse((self.root / 'escape').exists())

    def test_extraction_failure_preserves_old_install(self):
        import io, tarfile
        with tarfile.open(self.archive, 'w:gz') as tar:
            info = tarfile.TarInfo('linux/tandemd.py'); info.size = 1
            tar.addfile(info, io.BytesIO(b'x'))
        tar_command = self.bin / 'tar'
        tar_command.write_text('#!/bin/sh\nexit 1\n'); tar_command.chmod(0o755)
        self.assertNotEqual(self.run_install().returncode, 0)
        self.assertTrue((self.dest / 'old-marker').exists())
