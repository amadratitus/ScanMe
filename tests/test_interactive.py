import sys
import io
from contextlib import redirect_stdout, redirect_stderr
import unittest
from pathlib import Path
from unittest.mock import patch, Mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from scanme.interactive import wizard

class InteractiveTests(unittest.TestCase):
    def test_exit(self):
        with patch('builtins.input', return_value='0'):
            self.assertEqual(wizard(Mock()), 0)

    def test_url(self):
        run = Mock(return_value=0)
        answers = ['1','hhhh','example.com','2','','','','0']
        with patch('builtins.input', side_effect=answers):
            self.assertEqual(wizard(run), 0)
        args = run.call_args.args[0]
        self.assertIn('modern', args)
        self.assertIn('https://example.com', args)
        self.assertIn('--verify', args)

    def test_eof(self):
        with patch('builtins.input', side_effect=EOFError):
            self.assertEqual(wizard(Mock()), 0)

    def test_cancel(self):
        run = Mock()
        with patch('builtins.input', side_effect=['1', ':cancel', '0']):
            wizard(run)
        run.assert_not_called()

    def test_concise_error(self):
        from scanme.cli import main
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            with self.assertRaises(ValueError):
                main(['--url', 'hhhh'], interactive=True)
        self.assertNotIn('usage:', err.getvalue())

    def test_navigation_all_operations(self):
        for choice in map(str, range(1, 12)):
            for command in ('cancel', ':cancel', 'BACK', 'exit', 'QUIT'):
                with self.subTest(choice=choice, command=command):
                    run = Mock()
                    with redirect_stdout(io.StringIO()), patch('builtins.input', side_effect=[choice, command, '0']):
                        self.assertEqual(wizard(run), 0)
                    run.assert_not_called()

    def test_verify_retry_cancel(self):
        run = Mock()
        out = io.StringIO()
        with redirect_stdout(out), patch('builtins.input', side_effect=['11', '', 'missing.png', 'cancel', '0']):
            self.assertEqual(wizard(run), 0)
        self.assertIn('File not found', out.getvalue())
        self.assertIn('Returning to main menu', out.getvalue())
        run.assert_not_called()

    def test_interrupt_and_eof(self):
        for answers in (['11', KeyboardInterrupt, '0'], ['11', EOFError], [KeyboardInterrupt]):
            with self.subTest(answers=answers), redirect_stdout(io.StringIO()), patch('builtins.input', side_effect=answers):
                self.assertEqual(wizard(Mock()), 0)

    def test_password_literal(self):
        from scanme.interactive import ask
        with patch('scanme.interactive.getpass', return_value='cancel'):
            self.assertEqual(ask('Password', secret=True), 'cancel')

    def test_leading_zero_exit(self):
        for value in ('00', '0000000000', ' 00 '):
            with patch('builtins.input', side_effect=[value]), redirect_stdout(io.StringIO()):
                self.assertEqual(wizard(Mock()), 0)

    def test_existing_output_choices(self):
        from tempfile import TemporaryDirectory
        import os
        for action, extra, expected in [('1', ['new'], 'new'), ('2', ['y'], 'scanme'), ('0', [], None)]:
            with TemporaryDirectory() as tmp:
                previous = Path.cwd()
                try:
                    os.chdir(tmp)
                    Path('output').mkdir()
                    Path('output/scanme.png').write_bytes(b'original')
                    run = Mock(return_value=0)
                    answers = ['7', '24143141324124', '', '', '', '', action, *extra]
                    answers += ['', '00'] if expected else ['00']
                    with patch('builtins.input', side_effect=answers), redirect_stdout(io.StringIO()):
                        self.assertEqual(wizard(run), 0)
                    if expected:
                        args = run.call_args.args[0]
                        self.assertEqual(args[args.index('--name')+1], expected)
                        self.assertEqual('--overwrite' in args, action == '2')
                    else:
                        run.assert_not_called()
                    self.assertEqual(Path('output/scanme.png').read_bytes(), b'original')
                finally:
                    os.chdir(previous)
