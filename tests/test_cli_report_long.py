import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import cli


class ReportLongTests(unittest.TestCase):
    def test_reports_overlong_lines(self):
        handle = tempfile.NamedTemporaryFile('w', suffix='.md', delete=False, encoding='utf-8')
        handle.write('supercalifragilistic\n')
        handle.close()
        path = Path(handle.name)
        self.addCleanup(path.unlink)
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main([str(path), '--report-long', '--width', '10'])
        self.assertEqual(code, 0)
        self.assertIn('1 line(s) over 10', err.getvalue())


if __name__ == '__main__':
    unittest.main()
