from contextlib import redirect_stderr
from io import StringIO
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scanme import generate, main
from scanme.batch import load

class StabilityTests(unittest.TestCase):
    def test_missing_decoder_no_output(self):
        with tempfile.TemporaryDirectory() as d:
            with patch('scanme.verification.require_decoder', side_effect=ValueError('Decoder unavailable')):
                with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                    main(['--text','hello','--verify','--output',d])
            self.assertEqual(list(Path(d).iterdir()), [])

    def test_invalid_payload(self):
        for value in (None, 42, b'hello'):
            with self.assertRaises(ValueError):
                generate(value)

    def test_string_batch_path(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'input.csv'
            path.write_text('name,type,data\na,text,hello\n')
            self.assertEqual(load(str(path))[0]['data'], 'hello')

    def test_dangling_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'scanme.png'
            try:
                path.symlink_to(Path(d)/'missing')
            except (OSError, NotImplementedError):
                self.skipTest('Symlinks unavailable')
            with self.assertRaises(FileExistsError):
                generate('hello', d)
            self.assertFalse((Path(d)/'missing').exists())

    def test_presets_decode(self):
        for preset in ('classic', 'modern', 'dots'):
            with self.subTest(preset=preset), tempfile.TemporaryDirectory() as d:
                self.assertEqual(main(['--url','https://example.com','--preset',preset,'--output',d,'--verify']),0)
