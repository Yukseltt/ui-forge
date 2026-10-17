import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "uiaudit.py")

DARK = "@media (prefers-color-scheme: dark){body{color:var(--fg)}}\n"
HEAD = '<html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head><body>%s</body></html>'


def run(path, *extra):
    p = subprocess.run([sys.executable, SCRIPT, path] + list(extra),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       universal_newlines=True)
    return p


class Base(unittest.TestCase):
    def audit(self, name, content, dark=True):
        """Write one file (+ a dark-mode css so no-dark-mode stays quiet)."""
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, name), "w") as f:
                f.write(content)
            if dark:
                with open(os.path.join(d, "dark.css"), "w") as f:
                    f.write(DARK)
            p = run(d, "--json")
            return json.loads(p.stdout)["findings"]

    def rules(self, name, content, dark=True):
        return [f["rule"] for f in self.audit(name, content, dark)]


class HtmlRules(Base):
    def test_img_alt(self):
        self.assertIn("img-alt", self.rules("a.html", HEAD % '<img src="x.png">'))
        self.assertNotIn("img-alt", self.rules("a.html", HEAD % '<img src="x.png" alt="">'))
        self.assertNotIn("img-alt", self.rules("a.html", HEAD % '<img src="x.png" alt="Logo">'))

    def test_button_name(self):
        r = lambda b: self.rules("a.html", HEAD % b)
        self.assertIn("button-name", r("<button></button>"))
        self.assertIn("button-name", r("<button><svg><path d='M0'/></svg></button>"))
        self.assertIn("button-name", r('<button><img src="i.png"></button>'))
        self.assertNotIn("button-name", r("<button>Save</button>"))
        self.assertNotIn("button-name", r('<button aria-label="Close"><svg></svg></button>'))
        self.assertNotIn("button-name", r('<button title="Close"><svg></svg></button>'))
        self.assertNotIn("button-name", r('<button><img src="i.png" alt="Go"></button>'))

    def test_link_name(self):
        r = lambda b: self.rules("a.html", HEAD % b)
        self.assertIn("link-name", r('<a href="/x"><svg></svg></a>'))
        self.assertNotIn("link-name", r('<a href="/x">Home</a>'))
        self.assertNotIn("link-name", r('<a href="/x" aria-label="Home"><svg></svg></a>'))
        self.assertNotIn("link-name", r('<a name="anchor"></a>'))

    def test_input_label(self):
        r = lambda b: self.rules("a.html", HEAD % b)
        self.assertIn("input-label", r('<input type="text" placeholder="Name">'))
        self.assertIn("input-label", r("<select><option>a</option></select>"))
        self.assertIn("input-label", r("<textarea></textarea>"))
        self.assertNotIn("input-label", r('<input type="hidden" name="a">'))
        self.assertNotIn("input-label", r('<input type="submit" value="Go">'))
        self.assertNotIn("input-label", r('<input aria-label="Name">'))
        self.assertNotIn("input-label", r('<label for="n">N</label><input id="n">'))
        self.assertNotIn("input-label", r("<label>Name <input></label>"))

    def test_viewport(self):
        self.assertIn("viewport-meta", self.rules("a.html", "<html><head></head><body>x</body></html>"))
        self.assertNotIn("viewport-meta", self.rules("a.html", HEAD % "x"))
        self.assertNotIn("viewport-meta", self.rules("frag.html", "<div>x</div>"))
        z = ('<html><head><meta name="viewport" content="width=device-width, '
             'user-scalable=no"></head></html>')
        self.assertIn("viewport-zoom", self.rules("a.html", z))
        z2 = z.replace("user-scalable=no", "maximum-scale=1")
        self.assertIn("viewport-zoom", self.rules("a.html", z2))
        self.assertNotIn("viewport-zoom", self.rules("a.html", HEAD % "x"))

    def test_inline_style_and_style_block(self):
        self.assertIn("font-size-min", self.rules("a.html", HEAD % '<p style="font-size: 10px">x</p>'))
        page = '<html><head><style>\np{font-size:9px}\n</style></head></html>'
        f = [x for x in self.audit("a.html", page) if x["rule"] == "font-size-min"]
        self.assertEqual(f[0]["line"], 2)


class CssRules(Base):
    def test_font_size(self):
        self.assertIn("font-size-min", self.rules("a.css", "p{font-size:11px}"))
        self.assertIn("font-size-min", self.rules("a.css", "p{font-size:0.7rem}"))
        self.assertNotIn("font-size-min", self.rules("a.css", "p{font-size:12px}"))
        self.assertNotIn("font-size-min", self.rules("a.css", "p{font-size:0.75rem}"))

    def test_outline_none(self):
        self.assertIn("outline-none", self.rules("a.css", "a:focus{outline:none}"))
        self.assertIn("outline-none", self.rules("a.css", "button{outline:0}"))
        self.assertNotIn("outline-none", self.rules(
            "a.css", "a:focus{outline:none;box-shadow:0 0 0 2px blue}"))
        self.assertNotIn("outline-none", self.rules(
            "a.css", "a:focus{outline:none}\na:focus-visible{outline:2px solid blue}"))
        self.assertNotIn("outline-none", self.rules(
            "a.css", "a:focus:not(:focus-visible){outline:none}\na:focus-visible{outline:2px solid}"))
        self.assertNotIn("outline-none", self.rules("a.css", "a{outline:2px solid red}"))

    def test_hardcoded_colors(self):
        many = "".join("a%d{color:#%d%d%d}\n" % (i, i, i, i) for i in range(7))
        self.assertIn("hardcoded-colors", self.rules("a.css", many))
        self.assertNotIn("hardcoded-colors", self.rules("a.css", many[:60]))
        tokens = ":root{--a:#fff;--b:#000;--c:#111;--d:#222;--e:#333;--f:#444;--g:#555}\n"
        uses = "".join("a%d{color:var(--a)}\n" % i for i in range(7))
        self.assertNotIn("hardcoded-colors", self.rules("a.css", tokens + uses))
        counted = [x for x in self.audit("a.css", many) if x["rule"] == "hardcoded-colors"]
        self.assertEqual(len(counted), 1)

    def test_fixed_width(self):
        self.assertIn("fixed-width", self.rules("a.css", ".w{width:1200px}"))
        self.assertIn("fixed-width", self.rules("a.css", ".w{min-width:1100px}"))
        self.assertNotIn("fixed-width", self.rules("a.css", ".w{max-width:1200px}"))
        self.assertNotIn("fixed-width", self.rules("a.css", ".w{width:800px}"))

    def test_dark_mode(self):
        self.assertIn("no-dark-mode", self.rules("a.css", "a{color:red}", dark=False))
        for ok in ("@media (prefers-color-scheme: dark){a{color:red}}",
                   ":root{color-scheme: light dark}", "a{color:light-dark(#fff,#000)}",
                   '[data-theme="dark"] a{color:red}', ".dark a{color:red}"):
            self.assertNotIn("no-dark-mode", self.rules("a.css", ok, dark=False), ok)
        self.assertEqual(self.rules("a.css", "a{color:red}", dark=False).count("no-dark-mode"), 1)


class JsxRules(Base):
    def test_img_alt(self):
        self.assertIn("img-alt", self.rules("A.tsx", 'const A=()=><img src="x" />;'))
        self.assertNotIn("img-alt", self.rules("A.tsx", 'const A=()=><img src="x" alt="" />;'))
        self.assertNotIn("img-alt", self.rules("A.tsx", "const A=()=><img src={s} alt={t} />;"))
        self.assertNotIn("img-alt", self.rules("A.tsx", "const A=(p)=><img {...p} />;"))

    def test_multiline_and_expressions(self):
        src = ('const A=()=>(\n<button\n  onClick={() => go(a > b)}\n  className="x"\n>\n'
               '  <svg viewBox="0 0 1 1" />\n</button>);')
        f = [x for x in self.audit("A.jsx", src) if x["rule"] == "button-name"]
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0]["line"], 2)
        self.assertNotIn("button-name", self.rules("A.jsx", "const A=()=><button>{label}</button>;"))
        self.assertNotIn("button-name", self.rules("A.jsx", "const A=()=><button><Icon /></button>;"))
        self.assertNotIn("button-name", self.rules(
            "A.jsx", 'const A=()=><button aria-label="Close"><svg/></button>;'))

    def test_input_label(self):
        self.assertIn("input-label", self.rules("A.tsx", 'const A=()=><input type="text" />;'))
        self.assertNotIn("input-label", self.rules(
            "A.tsx", 'const A=()=><><label htmlFor="n">N</label><input id="n" /></>;'))
        self.assertNotIn("input-label", self.rules(
            "A.tsx", "const A=()=><label>N<input /></label>;"))

    def test_style_objects(self):
        self.assertIn("font-size-min", self.rules("A.jsx", "const A=()=><p style={{ fontSize: 10 }}>x</p>;"))
        self.assertIn("font-size-min", self.rules("A.jsx", "const A=()=><p style={{ fontSize: '10px' }}>x</p>;"))
        self.assertNotIn("font-size-min", self.rules("A.jsx", "const A=()=><p style={{ fontSize: 14 }}>x</p>;"))
        self.assertIn("fixed-width", self.rules("A.jsx", "const A=()=><div style={{ width: 1400 }} />;"))
        self.assertNotIn("fixed-width", self.rules("A.jsx", "const A=()=><div style={{ maxWidth: 1400 }} />;"))
        self.assertIn("outline-none", self.rules("A.jsx", "const A=()=><a style={{ outline: 'none' }}>x</a>;"))

    def test_tailwind_dark(self):
        self.assertNotIn("no-dark-mode", self.rules(
            "A.jsx", 'const A=()=><p className="dark:text-white">x</p>;', dark=False))


class Cli(Base):
    def test_json_shape_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "a.html"), "w") as f:
                f.write(HEAD % '<img src="x">')
            p = run(d, "--json")
            self.assertEqual(p.returncode, 1)
            data = json.loads(p.stdout)
            self.assertEqual(set(data), {"summary", "findings"})
            self.assertEqual(data["summary"]["errors"], 1)
            self.assertEqual(data["summary"]["warnings"], 1)  # no-dark-mode
            self.assertEqual(
                set(data["findings"][0]),
                {"rule", "severity", "file", "line", "message", "fix"})
            txt = run(d)
            self.assertIn("img-alt", txt.stdout)
            self.assertIn("error(s)", txt.stdout)

    def test_clean_and_strict(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "a.html"), "w") as f:
                f.write(HEAD % '<img src="x" alt="">')
            self.assertEqual(run(d).returncode, 0)
            self.assertEqual(run(d, "--strict").returncode, 1)  # no-dark-mode warning
            with open(os.path.join(d, "a.css"), "w") as f:
                f.write(DARK)
            self.assertEqual(run(d, "--strict").returncode, 0)

    def test_usage_error(self):
        p = run("/nonexistent/path/xyz")
        self.assertEqual(p.returncode, 2)

    def test_skip_and_exclude(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "node_modules"))
            os.makedirs(os.path.join(d, "legacy"))
            bad = '<img src="x">'
            for sub in ("node_modules", "legacy"):
                with open(os.path.join(d, sub, "a.html"), "w") as f:
                    f.write(bad)
            with open(os.path.join(d, "ok.css"), "w") as f:
                f.write(DARK)
            self.assertEqual(json.loads(run(d, "--json").stdout)["summary"]["files"], 2)
            p = run(d, "--json", "--exclude", "legacy")
            self.assertEqual(json.loads(p.stdout)["summary"]["files"], 1)
            self.assertEqual(p.returncode, 0)


class ReviewFixes(Base):
    def test_vue_svelte_scanned(self):
        self.assertIn("img-alt", self.rules("A.vue", '<template><img src="x"></template>'))
        self.assertIn("img-alt", self.rules("A.svelte", '<img src="x">'))
        for v in (':alt="x"', 'v-bind:alt="x"'):
            self.assertNotIn("img-alt", self.rules("A.vue", '<template><img src="x" %s></template>' % v))
        self.assertNotIn("img-alt", self.rules("A.svelte", '<img src="x" alt={x}>'))
        self.assertIn("button-name", self.rules("A.vue", "<template><button></button></template>"))
        self.assertNotIn("button-name", self.rules(
            "A.vue", '<template><button :aria-label="t"><svg></svg></button></template>'))
        self.assertNotIn("button-name", self.rules(
            "A.svelte", "<button aria-label={t}><svg></svg></button>"))
        self.assertIn("link-name", self.rules("A.svelte", '<a href="/x"></a>'))
        self.assertIn("input-label", self.rules("A.vue", "<template><input></template>"))

    def test_vue_style_block(self):
        r = self.rules("A.vue", "<template><p>x</p></template>\n<style>a{outline:none}</style>")
        self.assertIn("outline-none", r)
        r = self.rules("A.svelte", "<p>x</p><style>p{font-size:10px}</style>")
        self.assertIn("font-size-min", r)

    def test_zero_files_warning(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "a.txt"), "w") as f:
                f.write("x")
            p = run(d)
            self.assertEqual(p.returncode, 0)
            self.assertIn("no .html/.htm/.css/.jsx/.tsx/.vue/.svelte files found", p.stderr)
            self.assertEqual(run(d, "--strict").returncode, 1)
            with open(os.path.join(d, "a.vue"), "w") as f:
                f.write("<p>x</p>")
            self.assertNotIn("no .html", run(d).stderr)

    def test_icon_name_unverified(self):
        r = lambda c: self.rules("A.jsx", "const A=()=>%s;" % c)
        for c in ("<button><X/></button>", '<a href="/x"><Icon size={16}/></a>',
                  '<button><Icon/><span aria-hidden="true">x</span></button>'):
            rr = r(c)
            self.assertIn("icon-name-unverified", rr, c)
            self.assertNotIn("button-name", rr)
            self.assertNotIn("link-name", rr)
        for c in ("<button><X/> Save</button>", '<button aria-label="Close"><X/></button>',
                  '<button title="Close"><X/></button>', "<button {...p}><X/></button>"):
            self.assertNotIn("icon-name-unverified", r(c), c)
        rr = r('<button><span aria-hidden="true">x</span></button>')
        self.assertIn("button-name", rr)
        self.assertNotIn("icon-name-unverified", rr)
        self.assertIn("link-name", r('<a href="/x"><span aria-hidden="true">x</span></a>'))
        self.assertIn("button-name", r("<button></button>"))
        f = [x for x in self.audit("A.jsx", "const A=()=><button><X/></button>;")
             if x["rule"] == "icon-name-unverified"][0]
        self.assertEqual(f["severity"], "warning")

    def test_tailwind_outline_none(self):
        r = lambda c: self.rules("A.jsx", 'const A=()=><input className="%s"/>;' % c)
        self.assertIn("outline-none", r("p-2 outline-none"))
        self.assertIn("outline-none", r("outline-0"))
        self.assertIn("outline-none", r("focus:outline-none"))
        self.assertNotIn("outline-none", r("outline-none focus-visible:ring-2"))
        self.assertNotIn("outline-none", r("outline-none focus:ring"))
        self.assertNotIn("outline-none", r("focus:outline-none focus-visible:outline"))
        self.assertNotIn("outline-none", r("p-2"))
        h = self.rules("a.html", HEAD % '<button class="outline-none">Go</button>')
        self.assertIn("outline-none", h)

    def test_css_outline_not_silenced_by_tailwind(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "a.css"), "w") as f:
                f.write("a{outline:none}" + DARK)
            with open(os.path.join(d, "B.jsx"), "w") as f:
                f.write('const B=()=><i className="focus-visible:ring-2">x</i>;')
            fs = json.loads(run(d, "--json").stdout)["findings"]
            self.assertTrue(any(x["rule"] == "outline-none" and x["file"].endswith("a.css")
                                for x in fs))
            with open(os.path.join(d, "a.css"), "a") as f:
                f.write("\na:focus-visible{outline:2px solid}")
            fs = json.loads(run(d, "--json").stdout)["findings"]
            self.assertFalse(any(x["rule"] == "outline-none" for x in fs))

    def test_exclude_option_order(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "legacy"))
            with open(os.path.join(d, "legacy", "a.html"), "w") as f:
                f.write('<img src="x">')
            with open(os.path.join(d, "x.css"), "w") as f:
                f.write("a{font-size:8px}" + DARK)
            with open(os.path.join(d, "ok.css"), "w") as f:
                f.write(DARK)
            for args in (["--exclude", "legacy", d], [d, "--exclude", "legacy"],
                         [d, "--exclude", "legacy", "--exclude", "x.css", "--json"]):
                p = subprocess.run([sys.executable, SCRIPT] + args, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, universal_newlines=True)
                self.assertNotEqual(p.returncode, 2, p.stderr)
                self.assertNotIn("legacy", p.stdout)
            data = json.loads(p.stdout)
            self.assertEqual(data["summary"]["files"], 1)  # only ok.css
            self.assertNotIn("font-size-min", data["summary"]["by_rule"])

    def test_dark_detection(self):
        no = lambda n, c: self.assertIn("no-dark-mode", self.rules(n, c, dark=False), c)
        yes = lambda n, c: self.assertNotIn("no-dark-mode", self.rules(n, c, dark=False), c)
        no("a.css", ":root{color-scheme: light}")
        no("A.jsx", "import t from './theme.dark';\nconst A=()=><p>x</p>;")
        no("A.jsx", 'import t from "theme.dark.css";\nconst A=()=><p>x</p>;')
        yes("a.css", ":root{color-scheme: dark}")
        yes("a.css", "html.dark{color:red}")
        yes("a.css", ".dark{color:red}")
        yes("a.css", ".dark .x{color:red}")
        yes("a.css", ":is(.dark a){color:red}")

    def test_tailwind_arbitrary_values(self):
        r = lambda c: self.rules("A.jsx", 'const A=()=><p className="%s">x</p>;' % c)
        self.assertIn("fixed-width", r("w-[1200px]"))
        self.assertIn("fixed-width", r("md:min-w-[1100px]"))
        self.assertNotIn("fixed-width", r("w-[800px] min-w-[1000px] max-w-[1400px]"))
        self.assertIn("font-size-min", r("text-[10px]"))
        self.assertNotIn("font-size-min", r("text-[14px] text-[#fff]"))


if __name__ == "__main__":
    unittest.main()
