import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTRAST = os.path.join(ROOT, "scripts", "contrast.py")
UIAUDIT = os.path.join(ROOT, "scripts", "uiaudit.py")


def run(script, *args):
    return subprocess.run([sys.executable, script] + list(args),
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True)


class ContrastEdge(unittest.TestCase):
    def test_space_syntax_with_slash_alpha(self):
        a = run(CONTRAST, "hsl(0 0% 0% / 0.5)", "#fff")
        b = run(CONTRAST, "rgb(0 0 0 / 50%)", "#fff")
        self.assertIn("3.98:1", a.stdout)
        self.assertIn("3.98:1", b.stdout)
        self.assertEqual(a.returncode, 1)

    def test_short_and_8_digit_hex(self):
        self.assertIn("21.00:1", run(CONTRAST, "#000", "#fff").stdout)
        self.assertIn("21.00:1", run(CONTRAST, "#000000ff", "#fff").stdout)

    def test_invalid_input_exit_2(self):
        self.assertEqual(run(CONTRAST, "#12", "#fff").returncode, 2)
        self.assertEqual(run(CONTRAST, "notacolor", "#fff").returncode, 2)

    def test_css_cycle_missing_and_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.css")
            with open(p, "w") as f:
                f.write(":root{--fg:var(--nope,#111);--bg:#fff;"
                        "--a:var(--b);--b:var(--a);}")
            ok = run(CONTRAST, "--css", p, "--pairs", "fg:bg")
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertIn("#111", ok.stdout)
            cyc = run(CONTRAST, "--css", p, "--pairs", "a:bg")
            self.assertEqual(cyc.returncode, 2)
            self.assertIn("cycle", cyc.stderr)
            miss = run(CONTRAST, "--css", p, "--pairs", "nope:bg")
            self.assertEqual(miss.returncode, 2)
            self.assertIn("not found", miss.stderr)
            self.assertEqual(run(CONTRAST, "--css", p + ".x", "--pairs", "fg:bg").returncode, 2)


class UiauditEdge(unittest.TestCase):
    def test_empty_dir_json(self):
        with tempfile.TemporaryDirectory() as d:
            p = run(UIAUDIT, "--json", d)
            self.assertEqual(p.returncode, 0, p.stderr)
            data = json.loads(p.stdout)
            self.assertEqual(data["summary"]["files"], 0)

    def test_single_file_path(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "one.html")
            with open(f, "w") as fh:
                fh.write("<img src=x>\n")
            p = run(UIAUDIT, "--json", f)
            self.assertEqual(p.returncode, 1)
            data = json.loads(p.stdout)
            self.assertEqual(data["summary"]["files"], 1)
            self.assertIn("img-alt", data["summary"]["by_rule"])

    def test_non_utf8_bytes_do_not_crash(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "bad.html")
            with open(f, "wb") as fh:
                fh.write(b'<img src="x" alt="caf\xe9 \xff">\n<a href=#></a>\n')
            p = run(UIAUDIT, "--json", f)
            self.assertNotIn("Traceback", p.stderr)
            self.assertEqual(p.returncode, 1)
            self.assertIn("link-name", json.loads(p.stdout)["summary"]["by_rule"])

    def test_large_minified_css_line(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "big.css")
            with open(f, "w") as fh:
                fh.write("a{color:#fff;" + "b:c;" * 250000 + "}")
            p = run(UIAUDIT, "--json", f)
            self.assertNotIn("Traceback", p.stderr)
            json.loads(p.stdout)


if __name__ == "__main__":
    unittest.main()
