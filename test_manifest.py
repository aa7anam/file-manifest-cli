import tempfile
import unittest
from pathlib import Path
from manifest import scan, compare


class ManifestTests(unittest.TestCase):
    def test_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'a').write_bytes(b'one')
            before = scan(root)
            (root / 'a').write_bytes(b'two')
            (root / 'b').write_bytes(b'new')
            self.assertEqual(compare(before, scan(root)), ['changed: a', 'unexpected: b'])
            (root / 'a').unlink()
            self.assertEqual(compare(before, scan(root)), ['missing: a', 'unexpected: b'])

    def test_invalid_root(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                scan(Path(temp) / 'missing')


if __name__ == '__main__':
    unittest.main()
