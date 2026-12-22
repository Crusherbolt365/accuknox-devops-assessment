import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from log_analyzer import analyze


class LogAnalyzerTests(unittest.TestCase):
    def test_counts_and_malformed_lines(self):
        lines = [
            '127.0.0.1 - - [10/Oct/2000:13:55:36 -0700] "GET /missing HTTP/1.1" 404 12',
            '127.0.0.1 - - [10/Oct/2000:13:55:37 -0700] "GET / HTTP/1.1" 200 5',
            '10.0.0.2 - - [10/Oct/2000:13:55:38 -0700] "GET /missing HTTP/1.1" 404 12',
            'bad line',
        ]
        total, errors, malformed, pages, ips = analyze(lines)
        self.assertEqual((total, errors, malformed), (3, 2, 1))
        self.assertEqual(pages['/missing'], 2)
        self.assertEqual(ips['127.0.0.1'], 2)


if __name__ == '__main__':
    unittest.main()
