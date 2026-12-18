import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

PATH = Path(__file__).resolve().parents[1] / 'scripts' / 'search.py'
spec = importlib.util.spec_from_file_location('search', PATH)
search = importlib.util.module_from_spec(spec)
spec.loader.exec_module(search)


class SearchTests(unittest.TestCase):
    def test_validation(self):
        for args in ([], [''], ['  '], ['x', '--limit', '0'], ['x', '--limit', '21'], ['x', '--region', 'bad'], ['x', '--time', 'z'], ['x', '--backend', 'no']):
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(search.main(args), 2)

    def test_normalization(self):
        items = [None, {}, {'href': 'javascript:bad'}, {'href': 'https://x.test/a', 'title': 'A'*400, 'body': 'b'*900}, {'href': 'https://x.test/a'}, {'url': 'http://x.test/b'}, {'url': 'https://x.test:999999/'}]
        result = search.normalize(items, 20)
        self.assertEqual(len(result), 2)
        self.assertEqual(len(result[0]['title']), 300)
        self.assertEqual(len(result[0]['snippet']), 800)
        self.assertIsNone(result[1]['title'])
        self.assertEqual(search.normalize(items, 1), result[:1])

    def call_worker(self, value):
        out, err = io.StringIO(), io.StringIO()
        with patch('ddgs.DDGS') as ddgs, contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            if isinstance(value, Exception):
                ddgs.return_value.text.side_effect = value
            else:
                ddgs.return_value.text.return_value = value
            status = search.main(['--worker', '  café "x" site:example.org  ', '--limit', '1'])
            return status, out.getvalue(), err.getvalue(), ddgs

    def test_unicode_empty_and_options(self):
        status, out, err, ddgs = self.call_worker([])
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(out), {'query': '  café "x" site:example.org  ', 'count': 0, 'results': []})
        self.assertFalse(err)
        ddgs.return_value.text.assert_called_once_with('  café "x" site:example.org  ', max_results=1, backend='auto')

    def test_errors(self):
        from ddgs.exceptions import DDGSException, RatelimitException, TimeoutException
        for exc, code, status in [(DDGSException('network'), 'search_failed', 4), (RatelimitException('limited'), 'rate_limited', 4), (TimeoutException('timeout'), 'timeout', 5), (DDGSException('429'), 'rate_limited', 4)]:
            with self.subTest(code=code):
                actual, out, err, _ = self.call_worker(exc)
                self.assertEqual(actual, status)
                self.assertEqual(json.loads(err)['error']['code'], code)
                self.assertFalse(out)

    def test_ddgs_no_results(self):
        from ddgs.exceptions import DDGSException
        status, out, err, _ = self.call_worker(DDGSException('No results found.'))
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(out)['results'], [])
        self.assertEqual(err, '')

    def test_process_timeout(self):
        err = io.StringIO()
        with patch.object(search.subprocess, 'run', side_effect=subprocess.TimeoutExpired('x', 30)), contextlib.redirect_stderr(err):
            self.assertEqual(search.main(['x']), 5)
        self.assertEqual(json.loads(err.getvalue())['error']['code'], 'timeout')

    def test_cli_exit_and_help(self):
        p = subprocess.run([sys.executable, str(PATH), ' ', '--limit', '1'], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        self.assertEqual(json.loads(p.stderr)['error']['code'], 'invalid_arguments')
        p = subprocess.run([sys.executable, str(PATH), '--help'], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0)
        self.assertIn('--limit', p.stdout)

    def test_dependency_error(self):
        p = subprocess.run([sys.executable, '-S', str(PATH), '--worker', 'query'], capture_output=True, text=True)
        self.assertEqual(p.returncode, 3)
        self.assertEqual(json.loads(p.stderr)['error']['code'], 'dependency_missing')

    def test_parent_success_exit(self):
        fake = subprocess.CompletedProcess([], 0, b'{"count":0}\n', b'')
        class Buffer:
            buffer = io.BytesIO()
        with patch.object(search.subprocess, 'run', return_value=fake), patch.object(search.sys, 'stdout', Buffer()):
            self.assertEqual(search.main(['x']), 0)

if __name__ == '__main__':
    unittest.main()
