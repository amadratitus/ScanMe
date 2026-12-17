from contextlib import redirect_stderr
from io import StringIO
import json
import tempfile
import unittest
from pathlib import Path
from scanme import main
from scanme.batch import load


class BatchTests(unittest.TestCase):
    def test_partial_failure(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            source = root / 'input.json'
            source.write_text(json.dumps([
                {'name':'first','type':'text','data':'private payload'},
                {'name':'bad','type':'url','data':'invalid'},
                {'name':'FIRST','type':'text','data':'duplicate'},
                {'name':'last','type':'url','data':'https://example.com'},
            ]))
            args = ['--batch',str(source),'--output',d]
            self.assertEqual(main(args), 1)
            report = root / 'batch-report.json'
            self.assertEqual([r['status'] for r in json.loads(report.read_text())], ['ok','failed','failed','ok'])
            self.assertNotIn('private payload', report.read_text())
            self.assertTrue((root / 'last.png').exists())
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                main(args)
    def test_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'input.csv'
            p.write_text('name,type,data\nhello,text,"Hello, world"\n')
            self.assertEqual(load(p)[0]['data'], 'Hello, world')
    def test_verify(self):
        try:
            import cv2
        except ImportError:
            self.skipTest('Optional decoder not installed')
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(main(['--text','Hello','--output',d,'--verify']),0)
            args = ['--decode',str(Path(d)/'scanme.png'),'--expected']
            self.assertEqual(main(args+['Hello']),0)
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                main(args+['Wrong'])
