#!/usr/bin/env python3
"""Verify the staging helper rejects malformed test fixtures before networking."""
import tempfile
from pathlib import Path
import unittest
from run_mpsu import parse_csv

class CsvTest(unittest.TestCase):
    def test_input(self):
        a = b"0000000000000000000000000000002a\n"
        b = b"0000000000000000ffffffffffffffff\n"
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "p.csv"
            path.write_bytes(a+b)
            self.assertEqual(parse_csv(path, 2), {42, (1<<64)-1})
            for name, data in [("duplicate", a+a), ("short", a),
                               ("long", a+b+a), ("bad-digit", a+b.replace(b"f",b"G")),
                               ("upper", b"1"+a[1:]+b), ("bom", b"\xef\xbb\xbf"+a+b),
                               ("crlf", (a+b).replace(b"\n",b"\r\n")), ("columns",a+b",0\n")]:
                with self.subTest(name=name):
                    path.write_bytes(data)
                    with self.assertRaises(ValueError):
                        parse_csv(path, 2)
            with self.assertRaises(ValueError):
                parse_csv(Path(d)/"p.CSV", 2)
            print("PASS  CSV guard: one valid fixture and nine rejected formats")

if __name__ == "__main__":
    unittest.main()
