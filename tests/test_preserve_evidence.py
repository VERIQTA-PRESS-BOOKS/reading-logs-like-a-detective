import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'tools' / 'preserve_evidence.py'

class PreserveEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='rld-preserve-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'evidence').mkdir()
        (self.root / 'evidence' / 'a.jsonl').write_text('{"id":1}\n', encoding='utf-8')
        (self.root / 'evidence' / 'b.txt').write_text('original\n', encoding='utf-8')

    def run_helper(self, source='evidence', working='working', manifest='evidence.sha256'):
        return subprocess.run([sys.executable, str(SCRIPT), source, working, manifest], cwd=self.root, capture_output=True, text=True)

    def digest(self, path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def test_fresh_repeat_collision_and_tamper(self):
        original = self.digest(self.root / 'evidence' / 'a.jsonl')
        self.assertEqual(self.run_helper().returncode, 0)
        baseline = self.digest(self.root / 'evidence.sha256')
        copied = self.digest(self.root / 'working' / 'a.jsonl')
        self.assertEqual(original, copied)
        self.assertNotEqual(self.run_helper().returncode, 0)
        self.assertEqual(self.digest(self.root / 'evidence.sha256'), baseline)
        self.assertEqual(self.digest(self.root / 'evidence' / 'a.jsonl'), original)
        self.assertEqual(self.digest(self.root / 'working' / 'a.jsonl'), copied)
        self.assertNotEqual(self.run_helper(working='other', manifest='evidence.sha256').returncode, 0)
        self.assertFalse((self.root / 'other').exists())
        (self.root / 'evidence' / 'a.jsonl').write_text('{"id":2}\n', encoding='utf-8')
        verify = subprocess.run(['sha256sum', '-c', 'evidence.sha256'], cwd=self.root, capture_output=True, text=True)
        self.assertNotEqual(verify.returncode, 0)
        self.assertEqual(self.digest(self.root / 'evidence.sha256'), baseline)
        self.assertEqual(self.digest(self.root / 'working' / 'a.jsonl'), copied)

    def test_working_copy_tampering_does_not_change_source_baseline(self):
        self.assertEqual(self.run_helper().returncode, 0)
        source = self.digest(self.root / 'evidence' / 'a.jsonl')
        (self.root / 'working' / 'a.jsonl').write_text('{"id":3}\n', encoding='utf-8')
        self.assertNotEqual(self.digest(self.root / 'working' / 'a.jsonl'), source)
        self.assertEqual(self.digest(self.root / 'evidence' / 'a.jsonl'), source)
        verify = subprocess.run(['sha256sum', '-c', 'evidence.sha256'], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(verify.returncode, 0)  # manifest names originals, not working files

    def test_missing_nested_and_existing_working(self):
        self.assertNotEqual(self.run_helper(source='missing').returncode, 0)
        self.assertNotEqual(self.run_helper(working='evidence/nested').returncode, 0)
        (self.root / 'working').mkdir()
        (self.root / 'working' / 'keep').write_text('keep', encoding='utf-8')
        self.assertNotEqual(self.run_helper().returncode, 0)
        self.assertEqual((self.root / 'working' / 'keep').read_text(), 'keep')

    def test_symlink_rejected(self):
        os.symlink(self.root / 'evidence' / 'a.jsonl', self.root / 'evidence' / 'link')
        self.assertNotEqual(self.run_helper().returncode, 0)
        self.assertFalse((self.root / 'working').exists())

if __name__ == '__main__':
    unittest.main()
