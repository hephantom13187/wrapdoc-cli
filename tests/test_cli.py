import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import cli


class CliTests(unittest.TestCase):
    def run_cli(self, argv):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main(argv)
        return code, out.getvalue(), err.getvalue()

    def write_temp(self, text):
        handle = tempfile.NamedTemporaryFile('w', suffix='.md', delete=False, encoding='utf-8')
        handle.write(text)
        handle.close()
        self.addCleanup(Path(handle.name).unlink)
        return handle.name

    def test_prints_wrapped_text(self):
        path = self.write_temp('a b c d e f\n')
        code, out, _ = self.run_cli([path, '--width', '5'])
        self.assertEqual(code, 0)
        self.assertEqual(out, 'a b c\nd e f\n')

    def test_in_place_rewrites_file(self):
        path = self.write_temp('a b c d e f\n')
        code, out, _ = self.run_cli([path, '-w', '5', '--in-place'])
        self.assertEqual(code, 0)
        self.assertEqual(out, '')
        self.assertEqual(Path(path).read_text(encoding='utf-8'), 'a b c\nd e f\n')

    def test_check_reports_pending_change(self):
        path = self.write_temp('a b c d e f\n')
        code, _, err = self.run_cli([path, '-w', '5', '--check'])
        self.assertEqual(code, 1)
        self.assertIn('would rewrap', err)

    def test_check_passes_on_wrapped_file(self):
        path = self.write_temp('a b c\nd e f\n')
        code, _, _ = self.run_cli([path, '-w', '5', '--check'])
        self.assertEqual(code, 0)

    def test_missing_file_exits_two(self):
        code, _, err = self.run_cli(['does-not-exist.md'])
        self.assertEqual(code, 2)
        self.assertIn('wrapdoc:', err)

    def test_zero_width_exits_two(self):
        with self.assertRaises(SystemExit) as caught:
            self.run_cli(['notes.md', '--width', '0'])
        self.assertEqual(caught.exception.code, 2)


if __name__ == '__main__':
    unittest.main()
