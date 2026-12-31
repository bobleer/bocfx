import io
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

from bocfx import asexec, bocfx


class InvalidArgumentTests(unittest.TestCase):
    def setUp(self):
        request = patch('requests.sessions.Session.request',
                        side_effect=AssertionError('unexpected HTTP request'))
        self.request = request.start()
        self.addCleanup(request.stop)

    def test_unknown_currency_does_not_exit_caller(self):
        with self.assertRaisesRegex(ValueError, 'FX'):
            bocfx(FX='USD,UNKNOWN')
        self.request.assert_not_called()

    def test_unknown_sort_does_not_exit_caller(self):
        with self.assertRaisesRegex(ValueError, 'sort'):
            bocfx(sort='unknown')
        self.request.assert_not_called()

    def test_invalid_time_fails_before_request(self):
        with self.assertRaisesRegex(ValueError, 'time'):
            bocfx(time='invalid')
        self.request.assert_not_called()

    def test_cli_reports_the_argument_and_returns_nonzero(self):
        errors = io.StringIO()
        with patch('sys.argv', ['bocfx', '-f', 'UNKNOWN']), redirect_stderr(errors):
            with self.assertRaises(SystemExit) as result:
                asexec()
        self.assertEqual(result.exception.code, 2)
        self.assertIn('FX', errors.getvalue())
        self.request.assert_not_called()
