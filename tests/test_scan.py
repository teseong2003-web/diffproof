import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/diffproof/scripts/scan.py'
spec = importlib.util.spec_from_file_location('scan', SCRIPT)
scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)


class ScanTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '-q')
        self.git('config', 'user.email', 'test@example.invalid')
        self.git('config', 'user.name', 'Test')
        (self.root / 'auth.py').write_text('old\n')
        (self.root / '.gitignore').write_text('ignored.txt\n')
        self.git('add', '.')
        self.git('commit', '-qm', 'initial')

    def git(self, *args):
        return subprocess.run(['git', '-C', str(self.root), *args], check=True, capture_output=True)

    def test_clean(self):
        self.assertEqual(scan.inventory(self.root)['changed_files'], 0)
        self.assertEqual(scan.inventory(self.root)['verification'], 'not_run')

    def test_staged_and_untracked(self):
        (self.root / 'auth.py').write_text('new\n')
        self.git('add', 'auth.py')
        (self.root / 'test_auth.py').write_text('example\n')
        (self.root / 'ignored.txt').write_text('ignored\n')
        report = scan.inventory(self.root)
        self.assertEqual(report['changed_files'], 2)
        self.assertIn('security-sensitive', report['files'][0]['tags'])
        self.assertIn('test', report['files'][1]['tags'])

    def test_opposite_edits_visible_despite_empty_head_diff(self):
        path = self.root / 'auth.py'
        path.write_text('staged update\n')
        self.git('add', 'auth.py')
        path.write_text('old\n')

        self.assertEqual(self.git('diff', 'HEAD', '--', 'auth.py').stdout, b'')
        self.assertNotEqual(self.git('diff', '--cached', '--', 'auth.py').stdout, b'')
        self.assertNotEqual(self.git('diff', '--', 'auth.py').stdout, b'')
        report = scan.inventory(self.root)
        self.assertEqual([(f['path'], f['status']) for f in report['files']], [('auth.py', 'MM')])
        self.assertEqual(report['verification'], 'not_run')

    def test_rename_keeps_old_risk(self):
        self.git('mv', 'auth.py', 'renamed.py')
        item = scan.inventory(self.root)['files'][0]
        self.assertEqual(item['previous_path'], 'auth.py')
        self.assertIn('security-sensitive', item['tags'])

    def test_unusual_filename(self):
        (self.root / 'hello world.py').write_text('x')
        self.assertEqual(scan.inventory(self.root)['files'][0]['path'], 'hello world.py')

    def test_deleted(self):
        (self.root / 'auth.py').unlink()
        self.assertIn('D', scan.inventory(self.root)['files'][0]['status'])

    def test_configuration_tags(self):
        self.assertIn('dependencies', scan.classify('package-lock.json'))
        self.assertIn('build-deploy', scan.classify('.github/workflows/ci.yml'))
        self.assertIn('data-schema', scan.classify('migrations/001.sql'))
        self.assertIn('security-sensitive', scan.classify('.env.local'))

    def test_invalid_repo(self):
        with tempfile.TemporaryDirectory() as other:
            with self.assertRaises(RuntimeError):
                scan.inventory(other)


if __name__ == '__main__':
    unittest.main()
