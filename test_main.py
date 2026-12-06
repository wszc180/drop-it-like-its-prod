"""Tests for the Drop It Like It's Prod entry's main.py.

Run with: python3 -m unittest test_main -v
"""

import os
import stat
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import main

EXCUSE = (
    "The production database is gone, but I can tell you exactly when: "
    "03:12, the moment I typed DROP TABLE."
)


class ReadEntryTests(unittest.TestCase):
    def write_tmp(self, data):
        fd, path = tempfile.mkstemp()
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        self.addCleanup(os.unlink, path)
        return path

    def test_reads_and_strips(self):
        path = self.write_tmp(("  " + EXCUSE + "  \n").encode())
        self.assertEqual(main.read_entry(path), EXCUSE)

    def test_the_shipped_excuse_is_valid(self):
        text = main.read_entry(main.entry_path())
        self.assertTrue(1 <= len(text) <= main.MAX_CHARS)
        self.assertIn("DROP TABLE", text)

    def test_crlf_normalized(self):
        path = self.write_tmp(b"line one\r\nline two\r\n")
        self.assertEqual(main.read_entry(path), "line one\nline two")

    def test_bom_tolerated(self):
        path = self.write_tmp(b"\xef\xbb\xbfOops, my bad.")
        self.assertEqual(main.read_entry(path), "Oops, my bad.")

    def test_empty_rejected(self):
        path = self.write_tmp(b"   \n")
        with self.assertRaises(ValueError):
            main.read_entry(path)

    def test_overlong_rejected(self):
        path = self.write_tmp(("x" * (main.MAX_CHARS + 1)).encode())
        with self.assertRaises(ValueError):
            main.read_entry(path)


class WriteOutputTests(unittest.TestCase):
    def test_writes_world_readable_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = main.OUTPUT_DIR
            main.OUTPUT_DIR = tmp
            try:
                out_path = main.write_output("hello entry")
            finally:
                main.OUTPUT_DIR = old
            with open(out_path, encoding="utf-8") as handle:
                self.assertEqual(handle.read(), "hello entry")
            self.assertEqual(stat.S_IMODE(os.stat(out_path).st_mode), 0o644)


if __name__ == "__main__":
    unittest.main()
