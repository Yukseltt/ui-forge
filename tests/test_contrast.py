import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "contrast.py")
_spec = importlib.util.spec_from_file_location("contrast", SCRIPT)
contrast = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(contrast)

CSS = """
:root { --fg: #111111; --bg: #ffffff; --muted: #777; --text: var(--fg); --cyc: var(--cyc2); --cyc2: var(--cyc); }
[data-theme=dark] { --fg: #eeeeee; --bg: #111111; }
@media (prefers-color-scheme: dark) { :root { --bg: #000; --fg: #fff; --alt: var(--missing, #fff); } }
"""


def run(*args):
    return subprocess.run([sys.executable, SCRIPT] + list(args),
                          capture_output=True, text=True)


def ratio(a, b):
    return contrast.evaluate(a, b)["ratio"]


class RatioTests(unittest.TestCase):
    def test_black_white(self):
        self.assertEqual(contrast.evaluate("black", "white")["ratio_display"], "21.00:1")

    def test_same_color(self):
        self.assertAlmostEqual(ratio("#336699", "#336699"), 1.0)

    def test_777_fails_aa(self):
        r = contrast.evaluate("#777", "#fff")
        self.assertEqual(r["ratio_display"], "4.48:1")
        self.assertFalse(r["results"]["aa_normal"]["pass"])
        self.assertTrue(r["results"]["aa_large"]["pass"])

    def test_767676_passes_aa(self):
        r = contrast.evaluate("#767676", "#fff")
        self.assertEqual(r["ratio_display"], "4.54:1")
        self.assertTrue(r["results"]["aa_normal"]["pass"])
        self.assertFalse(r["results"]["aaa_normal"]["pass"])

    def test_display_never_rounds_up(self):
        self.assertEqual(contrast.fmt_ratio(4.499), "4.49:1")
        self.assertEqual(contrast.fmt_ratio(4.478), "4.48:1")


class SyntaxTests(unittest.TestCase):
    def test_syntaxes_equal(self):
        forms = ["#ff0000", "#f00", "rgb(255, 0, 0)", "rgb(255 0 0)",
                 "rgb(100% 0% 0%)", "hsl(0, 100%, 50%)", "hsl(0deg 100% 50%)", "red"]
        for f in forms:
            self.assertEqual(contrast.parse_color(f)[:3], (255.0, 0.0, 0.0), f)

    def test_alpha_syntaxes(self):
        self.assertAlmostEqual(contrast.parse_color("#0008")[3], 0x88 / 255)
        self.assertAlmostEqual(contrast.parse_color("#00000080")[3], 128 / 255)
        self.assertAlmostEqual(contrast.parse_color("rgb(0 0 0 / 50%)")[3], 0.5)
        self.assertAlmostEqual(contrast.parse_color("rgba(0,0,0,.25)")[3], 0.25)
        self.assertAlmostEqual(contrast.parse_color("hsla(120, 100%, 25%, 0.5)")[3], 0.5)

    def test_hsl_green(self):
        r, g, b, _ = contrast.parse_color("hsl(120 100% 50%)")
        self.assertEqual((round(r), round(g), round(b)), (0, 255, 0))

    def test_bad_colors(self):
        for bad in ["nope", "#12", "#ggg", "rgb(1,2)", "transparent", ""]:
            with self.assertRaises(contrast.ColorError, msg=bad):
                contrast.parse_color(bad)

    def test_alpha_compositing(self):
        fg, bg, notes = contrast.effective_colors("rgba(0,0,0,0.5)", "#fff")
        self.assertAlmostEqual(fg[0], 127.5)
        self.assertTrue(notes)
        fg, bg, notes = contrast.effective_colors("#000", "rgba(0,0,0,0)")
        self.assertEqual(bg[:3], (255.0, 255.0, 255.0))
        self.assertIn("white", notes[0])


class CssTests(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".css")
        with os.fdopen(fd, "w") as fh:
            fh.write(CSS)
        self.addCleanup(os.remove, self.path)

    def test_contexts_and_var(self):
        e = contrast.check_css(CSS, [("text", "--bg")])
        ctx = {x["context"]: x for x in e}
        self.assertEqual(len(e), 3)
        self.assertEqual(ctx["light"]["foreground"], "#111111")
        self.assertEqual(ctx["[data-theme=dark]"]["foreground"], "#eeeeee")
        self.assertEqual(ctx["@media (prefers-color-scheme: dark) :root"]["background"], "#000")

    def test_fallback(self):
        e = contrast.check_css(CSS, [("--alt", "--bg")])
        self.assertEqual([x["context"] for x in e], ["@media (prefers-color-scheme: dark) :root"])
        self.assertEqual(e[0]["foreground"], "#fff")

    def test_errors(self):
        with self.assertRaises(contrast.ColorError):
            contrast.check_css(CSS, [("--nope", "--bg")])
        with self.assertRaises(contrast.ColorError):
            contrast.check_css(CSS, [("--cyc", "--bg")])

    def test_cli_css(self):
        p = run("--css", self.path, "--pairs", "fg:bg")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("[light]", p.stdout)
        p = run("--css", self.path, "--pairs", "muted:bg", "--level", "AAA")
        self.assertEqual(p.returncode, 1)
        p = run("--css", self.path, "--pairs", "muted:bg", "--level", "AA-large")
        self.assertEqual(p.returncode, 0)
        p = run("--css", self.path, "--pairs", "cyc:bg")
        self.assertEqual(p.returncode, 2)
        self.assertIn("cycle", p.stderr)

    def test_cli_css_json(self):
        p = run("--css", self.path, "--pairs=--fg:--bg", "--json")
        data = json.loads(p.stdout)
        self.assertEqual(data["mode"], "css")
        self.assertTrue(data["pass"])
        self.assertEqual({x["context"] for x in data["pairs"]},
                         {"light", "[data-theme=dark]",
                          "@media (prefers-color-scheme: dark) :root"})


class CliTests(unittest.TestCase):
    def test_exit_codes(self):
        self.assertEqual(run("#767676", "#fff").returncode, 0)
        self.assertEqual(run("#777", "#fff").returncode, 1)
        self.assertEqual(run("#777", "#nope").returncode, 2)
        self.assertEqual(run("#777").returncode, 2)
        self.assertEqual(run("transparent", "#fff").returncode, 2)

    def test_output(self):
        p = run("#767676", "#fff")
        self.assertTrue(p.stdout.startswith("4.54:1"))

    def test_json_shape(self):
        p = run("#777", "#fff", "--json")
        data = json.loads(p.stdout)
        for k in ("ratio", "ratio_display", "results", "pass", "notes"):
            self.assertIn(k, data)
        self.assertFalse(data["pass"])
        self.assertEqual(set(data["results"]),
                         {"aa_normal", "aa_large", "aaa_normal", "aaa_large", "non_text"})


class OklchAndLightDark(unittest.TestCase):
    def assertRgb(self, text, expected, tol=1.0):
        got = contrast.parse_color(text)
        for g, e in zip(got[:3], expected):
            self.assertLessEqual(abs(g - e), tol, (text, got))

    def test_oklch_known_values(self):
        self.assertRgb("oklch(0 0 0)", (0, 0, 0))
        self.assertRgb("oklch(1 0 0)", (255, 255, 255))
        self.assertRgb("oklch(100% 0 0)", (255, 255, 255))
        self.assertRgb("oklch(62.8% 0.2577 29.23)", (255, 0, 0))
        self.assertRgb("oklab(1 0 0)", (255, 255, 255))
        self.assertEqual(contrast.evaluate("oklch(0 0 0)", "oklch(1 0 0)")["ratio_display"],
                         "21.00:1")

    def test_oklch_alpha_and_units(self):
        self.assertAlmostEqual(contrast.parse_color("oklch(0 0 0 / 50%)")[3], 0.5)
        self.assertRgb("oklch(62.8% 0.2577 0.0812turn)", (255, 0, 0))
        self.assertRgb("oklch(62.8% 0.2577 29.23deg)", (255, 0, 0))

    def test_oklch_clipping_note(self):
        res = contrast.evaluate("oklch(0.7 0.4 150)", "#fff")
        self.assertIn("clipped to sRGB gamut", res["notes"])
        res = contrast.evaluate("oklch(0.5 0.05 150)", "#fff")
        self.assertNotIn("clipped to sRGB gamut", res["notes"])

    def test_oklch_invalid(self):
        self.assertEqual(run("oklch(1 0)", "#fff").returncode, 2)

    def test_oklch_cli(self):
        p = run("oklch(0 0 0)", "oklch(1 0 0)")
        self.assertEqual(p.returncode, 0)
        self.assertIn("21.00:1", p.stdout)

    def test_light_dark_single_color_rejected(self):
        p = run("light-dark(#111, #eee)", "#fff")
        self.assertEqual(p.returncode, 2)
        self.assertIn("light-dark()", p.stderr)

    def test_light_dark_css_contexts(self):
        entries = contrast.check_css(
            ":root{--fg:light-dark(#111111,#eeeeee);--bg:light-dark(#ffffff,#111111)}",
            [("fg", "bg")])
        ctx = {e["context"]: e for e in entries}
        self.assertEqual(len(entries), 2)
        light = ctx["light"]
        self.assertEqual((light["foreground"], light["background"]), ("#111111", "#ffffff"))
        self.assertIn("light-dark() evaluated as the light value", light["notes"])
        dark = [e for e in entries if "dark" in e["context"]][0]
        self.assertEqual((dark["foreground"], dark["background"]), ("#eeeeee", "#111111"))
        self.assertIn("light-dark() evaluated as the dark value", dark["notes"])

    def test_light_dark_in_dark_context_and_bad_pair(self):
        css = (":root{--fg:#111;--bg:#fff}"
               "[data-theme=dark]{--fg:light-dark(#111,#eee);--bg:#000}")
        entries = contrast.check_css(css, [("fg", "bg")])
        dark = [e for e in entries if e["context"] == "[data-theme=dark]"][0]
        self.assertEqual(dark["foreground"], "#eee")
        # a light-low-contrast pair is caught only in the light context
        entries = contrast.check_css(
            ":root{--fg:light-dark(#ccc,#fff);--bg:light-dark(#fff,#000)}", [("fg", "bg")])
        res = {e["context"]: e["ratio"] >= 4.5 for e in entries}
        self.assertFalse(res["light"])
        self.assertTrue(res["light-dark() dark"])


if __name__ == "__main__":
    unittest.main()
