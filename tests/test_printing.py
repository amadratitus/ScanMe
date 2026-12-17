import tempfile
import unittest
from pathlib import Path
from scanme import generate, main

class PrintingTests(unittest.TestCase):
    def test_pdf(self):
        with tempfile.TemporaryDirectory() as d:
            for paper in ('A4','A5','A6'):
                paths = generate('https://example.com', d, name=paper, formats=('png','svg','pdf'), paper=paper, title='Welcome', caption='Scan me', frame='rounded')
                self.assertEqual(len(paths), 3)
                self.assertTrue(paths[-1].read_bytes().startswith(b'%PDF-'))
    def test_invalid_layout(self):
        with tempfile.TemporaryDirectory() as d:
            for opts in ({'margin':100}, {'page_size':(0,100)}, {'title':'x'*501}, {'margin':float('nan')}):
                with self.assertRaises(ValueError):
                    generate('hello', d, formats=('png','pdf'), **opts)
            self.assertFalse(list(Path(d).iterdir()))
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(main(['--text','hello','--format','pdf','--page-size','100','150','--orientation','landscape','--align','right','--output',d]),0)
            self.assertTrue((Path(d)/'scanme.pdf').exists())
