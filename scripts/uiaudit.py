#!/usr/bin/env python3
"""uiaudit - heuristic static UI auditor (standard library only, Python 3.9+).

Usage:
    python3 scripts/uiaudit.py PATH [--json] [--strict] [--exclude GLOB]...

PATH is a file or a directory (scanned recursively for .html .htm .css .jsx
.tsx .vue .svelte; node_modules, .git, dist, build and .next are skipped).
.vue/.svelte markup is checked like HTML/JSX (Vue `:alt="x"` / `v-bind:alt`
and Svelte `alt={x}` count as present) and their <style> blocks like CSS.
--exclude takes one fnmatch glob matched against the relative path, the
basename and every path component; repeat it for several globs
(`--exclude a --exclude b`). If no file is found a warning goes to stderr
(exit 0, or 1 with --strict). Exit code: 1 if any error finding (with --strict, any finding),
0 otherwise, 2 on usage error (path does not exist).

This is a HEURISTIC static check built on regexes and a small tag scanner. It
is NOT a replacement for axe, Lighthouse or manual testing with a keyboard and
a screen reader. It favours few false positives over completeness: anything it
cannot know (spread props, component tags, dynamic ids) is skipped.

Rules (id, severity):
  img-alt          error    <img> without alt (alt="" is fine = decorative;
                            alt={...} and {...props} are accepted).
  button-name      error    <button> with no text, aria-label, aria-labelledby
                            or title. Only <svg> / <img> without alt inside
                            counts as unnamed, and so does a lone
                            <span aria-hidden="true">x</span> (hidden content
                            is ignored). {expr} children are assumed to
                            provide text.
  icon-name-unverified warning  <button>/<a href> whose only content is
                            <Component/> elements (capitalised, dotted or
                            dashed tags) and/or aria-hidden elements, with no
                            text, aria-label, aria-labelledby, title or spread
                            props: the component may not provide a name.
  link-name        error    <a href> with the same logic as button-name.
  input-label      error    <input> (not hidden/submit/button/reset/image),
                            <select>, <textarea> with no aria-label,
                            aria-labelledby, title, <label for=id> / htmlFor
                            in the same file, or wrapping <label>.
                            Placeholder alone does not count.
  viewport-meta    error    .html with <html>/<head> but no <meta name=viewport>.
  viewport-zoom    warning  viewport has user-scalable=no or maximum-scale=1.
  font-size-min    warning  font-size < 12px (rem/em < 0.75, 16px base) in CSS,
                            <style>, inline style or JSX style objects.
  outline-none     error    `outline: none|0`. In a rule whose selector has
                            :focus (or :focus-visible) it is OK only if the rule
                            has a box-shadow/border replacement or the file has
                            a :focus-visible rule. In any other selector it is
                            flagged when the file has no :focus-visible at all.
                            `:focus:not(:focus-visible)` is always accepted.
                            Only a CSS :focus-visible rule counts as the
                            file-level replacement (a Tailwind focus-visible:
                            class does not silence CSS rules). Tailwind: a
                            class/className with `outline-none` or `outline-0`
                            (also `focus:outline-none`) and no other focus: /
                            focus-visible: class on the same element is
                            flagged too.
  hardcoded-colors warning  one per file: literal colors (hex, rgb[a], hsl[a])
                            in property values exceed 5 and exceed var(--x)
                            usages. Custom property definitions are ignored.
  no-dark-mode     warning  once per scan: no prefers-color-scheme,
                            `color-scheme` containing dark, light-dark(,
                            [data-theme, a `.dark` CSS selector or Tailwind
                            dark: anywhere in scanned files.
  fixed-width      warning  width/min-width fixed px value above 1000px
                            (max-width is fine); also Tailwind w-[1200px] /
                            min-w-[1100px]. font-size-min also covers
                            Tailwind text-[10px].
"""
import argparse
import bisect
import fnmatch
import json
import os
import re
import sys

EXTS = (".html", ".htm", ".css", ".jsx", ".tsx", ".vue", ".svelte")
COMPONENT_EXTS = (".jsx", ".tsx", ".vue", ".svelte")
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next"}
COLOR_THRESHOLD = 5


# ---------------------------------------------------------------- utilities

def blank_comments(text, jsx):
    """Replace comments by spaces (newlines kept) so offsets/lines stay valid."""
    def blank(m):
        return re.sub(r"[^\n]", " ", m.group())
    text = re.sub(r"<!--.*?-->", blank, text, flags=re.S)
    text = re.sub(r"/\*.*?\*/", blank, text, flags=re.S)
    return text


class Tag(object):
    __slots__ = ("raw", "name", "attrs", "spread", "start", "end",
                 "closing", "selfclosing")


def parse_attrs(s):
    """Return (attrs, has_spread). attrs: lowercase name -> (kind, value)."""
    attrs, spread = {}, False
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c.isspace() or c == "/":
            i += 1
        elif c == "{":
            spread = True
            i = skip_braces(s, i)
        else:
            m = re.compile(r"[^\s=/>{}\"']+").match(s, i)
            if not m:
                i += 1
                continue
            name = m.group().lower()
            if name == "htmlfor":
                name = "for"
            elif name == "classname":
                name = "class"
            elif name == "v-bind":
                spread = True  # Vue v-bind="obj"
            if name.startswith("v-bind:"):
                name = name[7:]
            elif name.startswith(":") and len(name) > 1:
                name = name[1:]  # Vue :alt="x"
            i = m.end()
            j = i
            while j < n and s[j].isspace():
                j += 1
            if j < n and s[j] == "=":
                j += 1
                while j < n and s[j].isspace():
                    j += 1
                if j < n and s[j] in "\"'":
                    e = s.find(s[j], j + 1)
                    e = n if e < 0 else e
                    attrs[name] = ("str", s[j + 1:e])
                    i = e + 1
                elif j < n and s[j] == "{":
                    e = skip_braces(s, j)
                    attrs[name] = ("expr", s[j + 1:e - 1].strip())
                    i = e
                else:
                    m2 = re.compile(r"[^\s>]+").match(s, j)
                    attrs[name] = ("str", m2.group() if m2 else "")
                    i = m2.end() if m2 else j
            else:
                attrs[name] = ("bool", "")
    return attrs, spread


def skip_braces(s, i):
    """s[i] == '{'; return index just past the matching '}'."""
    depth, quote, n = 0, None, len(s)
    while i < n:
        c = s[i]
        if quote:
            if c == "\\":
                i += 1
            elif c == quote:
                quote = None
        elif c in "\"'`":
            quote = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return n


TAG_START = re.compile(r"<(/?)([A-Za-z][\w.:-]*)")


def scan_tags(text, jsx):
    tags, i = [], 0
    while True:
        i = text.find("<", i)
        if i < 0:
            break
        m = TAG_START.match(text, i)
        if not m:
            i += 1
            continue
        j, depth, quote, n = m.end(), 0, None, len(text)
        end = -1
        while j < n:
            c = text[j]
            if quote:
                if c == quote:
                    quote = None
            elif c in "\"'":
                quote = c
            elif c == "{":
                depth += 1
            elif c == "}":
                depth = max(0, depth - 1)
            elif c == ">" and depth == 0:
                end = j + 1
                break
            elif c == "<" and depth == 0 and not quote:
                break  # malformed, a new tag starts
            j += 1
        if end < 0:
            i = m.end()
            continue
        t = Tag()
        t.raw = m.group(2)
        t.name = t.raw if jsx else t.raw.lower()
        body = text[m.end():end - 1]
        t.selfclosing = body.rstrip().endswith("/")
        t.attrs, t.spread = parse_attrs(body)
        t.start, t.end = i, end
        t.closing = bool(m.group(1))
        tags.append(t)
        i = end
    return tags


def find_close(tags, k):
    """Index of the closing tag matching tags[k], or None."""
    t = tags[k]
    if t.selfclosing:
        return None
    depth = 0
    for q in range(k + 1, len(tags)):
        u = tags[q]
        if u.name != t.name or u.selfclosing:
            continue
        if u.closing:
            if depth == 0:
                return q
            depth -= 1
        else:
            depth += 1
    return None


def has_attr(t, *names):
    for nm in names:
        a = t.attrs.get(nm)
        if a and (a[0] == "expr" or (a[0] == "str" and a[1].strip())):
            return True
    return False


def is_component(t, jsx):
    return jsx and (t.raw[0].isupper() or "." in t.raw or "-" in t.raw)


def has_name_content(content, jsx):
    """Classify button/link content: "named", "unnamed" or "icon".

    "icon" = only components / aria-hidden elements, so the name is unknown.
    """
    content = re.sub(r"\{\s*\}", "", content)
    if re.search(r"<svg\b[^>]*aria-label|<svg\b.*?<title\b[^>]*>\s*[^<\s]",
                 content, flags=re.S | re.I):
        return "named"
    content = re.sub(r"<svg\b.*?</svg>", "", content, flags=re.S | re.I)
    tags = scan_tags(content, jsx)
    pos, rest, comp, k = 0, [], False, 0
    while k < len(tags):
        t = tags[k]
        rest.append(content[pos:t.start])
        pos = t.end
        k += 1
        if t.closing:
            continue
        if t.name == "img" and has_attr(t, "alt", "aria-label"):
            return "named"
        if has_attr(t, "aria-label", "aria-labelledby"):
            return "named"
        if is_component(t, jsx):
            comp = True
        if t.attrs.get("aria-hidden", ("", ""))[1] == "true":
            c = find_close(tags, k - 1)
            if c is not None:  # skip hidden subtree
                pos = tags[c].end
                while k < len(tags) and tags[k].start < pos:
                    k += 1
    rest.append(content[pos:])
    joined = "".join(rest)
    if "{" in joined:
        return "named"  # {expression} children: cannot know
    text = re.sub(r"&nbsp;|&#160;", " ", joined)
    if text.strip():
        return "named"
    return "icon" if comp else "unnamed"


CLASS_SPLIT = re.compile(r"[\s\"'`,{}()]+")
FOCUS_TOKEN = re.compile(r"^(?:[\w-]+:)*!?(?:focus|focus-visible):(.+)$")
OUTLINE_TOKEN = re.compile(r"^(?:[\w-]+:)*!?outline-(?:none|0)$")
ARB_WIDTH = re.compile(r"^(?:[\w-]+:)*!?(?:min-w|w)-\[(\d*\.?\d+)px\]$")
ARB_FONT = re.compile(r"^(?:[\w-]+:)*!?text-\[(\d*\.?\d+)(px|rem|em)\]$")


def class_tokens(t):
    a = t.attrs.get("class")
    if not a or a[0] not in ("str", "expr"):
        return []
    return [x for x in CLASS_SPLIT.split(a[1]) if x]


def class_outline_none(tokens):
    """True if tokens remove the outline with no focus replacement class."""
    if not any(OUTLINE_TOKEN.match(x) for x in tokens):
        return False
    for x in tokens:
        m = FOCUS_TOKEN.match(x)
        if m and not re.match(r"!?outline-(?:none|0)$", m.group(1)):
            return False
    return True


# ------------------------------------------------------------------- audit

class Auditor(object):
    def __init__(self):
        self.findings = []
        self.texts = []  # comment-stripped texts for project-level checks

    def add(self, rule, sev, path, line, msg, fix):
        self.findings.append({"rule": rule, "severity": sev, "file": path,
                              "line": line, "message": msg, "fix": fix})

    def audit_file(self, path):
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                raw = fh.read()
        except OSError as e:
            sys.stderr.write("uiaudit: cannot read %s: %s\n" % (path, e))
            return
        ext = os.path.splitext(path)[1].lower()
        jsx = ext in COMPONENT_EXTS  # case-sensitive tags, components possible
        text = blank_comments(raw, jsx)
        if ext in (".vue", ".svelte"):  # script bodies are not markup
            text = re.sub(r"(<script\b[^>]*>)(.*?)(</script>)",
                          lambda m: m.group(1) + re.sub(r"[^\n]", " ", m.group(2))
                          + m.group(3), text, flags=re.S | re.I)
        self.texts.append(text)
        nl = [m.start() for m in re.finditer("\n", text)]

        def line(pos):
            return bisect.bisect_left(nl, pos) + 1

        rules = []  # (selector, [(prop, value, pos)])
        if ext in (".css",):
            rules += parse_css(text, 0)
        if ext in (".html", ".htm", ".vue", ".svelte"):
            for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", text, re.S | re.I):
                rules += parse_css(m.group(1), m.start(1))
        if ext in (".jsx", ".tsx"):
            rules += parse_jsx_styles(text)
        if ext != ".css":
            tags = scan_tags(text, jsx)
            for t in tags:
                a = t.attrs.get("style")
                if a and a[0] == "str" and not t.closing:
                    rules.append(("", parse_decls(a[1], t.start)))
            self.check_markup(path, text, tags, jsx, ext, line)
        self.check_css(path, text, rules, line)

    # -- markup rules
    def check_markup(self, path, text, tags, jsx, ext, line):
        labels_for, label_ranges = set(), []
        for k, t in enumerate(tags):
            if t.name == "label" and not t.closing:
                if "for" in t.attrs:
                    labels_for.add(t.attrs["for"][1])
                c = find_close(tags, k)
                if c is not None:
                    label_ranges.append((t.end, tags[c].start))
        for k, t in enumerate(tags):
            if t.closing:
                continue
            toks = class_tokens(t)
            if toks:
                self.check_classes(path, t, toks, line)
            if t.name == "img":
                if "alt" not in t.attrs and not t.spread and \
                        t.attrs.get("role", ("", ""))[1] not in ("presentation", "none"):
                    self.add("img-alt", "error", path, line(t.start),
                             "<img> has no alt attribute",
                             'Add alt="describing text", or alt="" if decorative.')
            elif t.name in ("button", "a"):
                if t.spread or has_attr(t, "aria-label", "aria-labelledby", "title"):
                    continue
                if t.name == "a" and "href" not in t.attrs:
                    continue
                if t.attrs.get("aria-hidden", ("", ""))[1] == "true":
                    continue
                c = find_close(tags, k)
                if c is None and not t.selfclosing:
                    continue
                content = "" if c is None else text[t.end:tags[c].start]
                kind = has_name_content(content, jsx)
                what = "Button" if t.name == "button" else "Link"
                if kind == "icon":
                    self.add("icon-name-unverified", "warning", path, line(t.start),
                             "%s has icon-only content; the component may not "
                             "provide an accessible name" % what,
                             'Add aria-label="..." or visible text unless the '
                             "component renders an accessible name.")
                elif kind == "unnamed":
                    rule = "button-name" if t.name == "button" else "link-name"
                    self.add(rule, "error", path, line(t.start),
                             "%s has no accessible name" % what,
                             'Add visible text or aria-label="..." (icon-only: label it).')
            elif t.name in ("input", "select", "textarea"):
                if t.name == "input":
                    ty = t.attrs.get("type", ("str", "text"))
                    if ty[0] == "str" and ty[1].strip().lower() in (
                            "hidden", "submit", "button", "reset", "image"):
                        continue
                if t.spread or has_attr(t, "aria-label", "aria-labelledby", "title"):
                    continue
                idv = t.attrs.get("id")
                if idv and (idv[0] == "expr" or idv[1] in labels_for):
                    continue
                if any(a <= t.start < b for a, b in label_ranges):
                    continue
                self.add("input-label", "error", path, line(t.start),
                         "<%s> has no associated label" % t.name,
                         'Add <label for="id">, wrap it in <label>, or add aria-label. '
                         "Placeholder is not a label.")
        if ext in (".html", ".htm") and re.search(r"<(html|head)\b", text, re.I):
            vp = [t for t in tags if t.name == "meta" and
                  t.attrs.get("name", ("", ""))[1].lower() == "viewport"]
            if not vp:
                self.add("viewport-meta", "error", path, 1,
                         'Missing <meta name="viewport">',
                         '<meta name="viewport" content="width=device-width, initial-scale=1">')
            for t in vp:
                content = t.attrs.get("content", ("", ""))[1].lower()
                if re.search(r"user-scalable\s*=\s*(no|0)", content) or \
                        re.search(r"maximum-scale\s*=\s*1(\.0*)?\s*(,|;|$)", content):
                    self.add("viewport-zoom", "warning", path, line(t.start),
                             "Viewport disables pinch zoom",
                             "Remove user-scalable=no / maximum-scale=1.")

    def check_classes(self, path, t, toks, line):
        """Tailwind utility checks on one class / className value."""
        if class_outline_none(toks):
            self.add("outline-none", "error", path, line(t.start),
                     "outline-none class without a focus:/focus-visible: replacement",
                     "Add e.g. focus-visible:ring-2 or focus-visible:outline.")
        for x in toks:
            m = ARB_WIDTH.match(x)
            if m and float(m.group(1)) > 1000:
                self.add("fixed-width", "warning", path, line(t.start),
                         "%s is a fixed width above 1000px" % x,
                         "Use max-w-*, w-full, or min()/clamp() so it fits small screens.")
            m = ARB_FONT.match(x)
            if m:
                n = float(m.group(1))
                if (n if m.group(2) == "px" else n * 16) < 12:
                    self.add("font-size-min", "warning", path, line(t.start),
                             "%s is below 12px" % x,
                             "Use at least 12px (text-xs); 16px for body text.")

    # -- CSS-ish rules
    def check_css(self, path, text, rules, line):
        focus_visible = any(":focus-visible" in s.replace(":not(:focus-visible)", "")
                            for s, _ in rules)
        literals, vars_, first = 0, 0, None
        for sel, decls in rules:
            sel_clean = sel.replace(":not(:focus-visible)", "")
            focus_sel = bool(re.search(r":focus(?!-within)", sel_clean))
            for prop, val, pos in decls:
                v = val.strip().lower()
                v = re.sub(r"\s*!important\s*$", "", v)
                if prop.startswith("--"):
                    continue
                if prop == "font-size":
                    m = re.match(r"(\d*\.?\d+)(px|rem|em)\b", v)
                    if m:
                        n = float(m.group(1))
                        px = n if m.group(2) == "px" else n * 16
                        if px < 12:
                            self.add("font-size-min", "warning", path, line(pos),
                                     "font-size %s is below 12px" % v,
                                     "Use at least 12px (0.75rem); 16px for body text.")
                elif prop in ("width", "min-width"):
                    m = re.match(r"(\d*\.?\d+)px$", v)
                    if m and float(m.group(1)) > 1000:
                        self.add("fixed-width", "warning", path, line(pos),
                                 "%s: %s is a fixed width above 1000px" % (prop, v),
                                 "Use max-width, %, or min()/clamp() so it fits small screens.")
                elif prop == "outline" and re.match(r"(none|0)(\s|$|;)", v + " "):
                    if ":not(:focus-visible)" in sel and not focus_sel:
                        continue
                    if focus_sel:
                        repl = any(
                            (p == "box-shadow" or p.startswith("border")) and
                            x.strip().lower() not in ("none", "0", "0 none")
                            for p, x, _ in decls)
                        if repl or focus_visible:
                            continue
                        msg = "outline removed on focus without a replacement indicator"
                    else:
                        if focus_visible:
                            continue
                        msg = "outline removed and the file has no :focus-visible style"
                    self.add("outline-none", "error", path, line(pos), msg,
                             "Keep the outline or add a visible :focus-visible "
                             "style (outline/box-shadow).")
                stripped = re.sub(r"var\(--[\w-]+\s*,[^()]*\)", "var(--x)", v)
                vars_ += len(re.findall(r"var\(\s*--", stripped))
                found = re.findall(r"#[0-9a-f]{3,8}\b|\brgba?\(|\bhsla?\(", stripped)
                if found and not prop.startswith("--"):
                    literals += len(found)
                    if first is None:
                        first = pos
        if literals > COLOR_THRESHOLD and literals > vars_:
            self.add("hardcoded-colors", "warning", path, line(first),
                     "%d literal colors vs %d var(--*) usages" % (literals, vars_),
                     "Move colors into CSS custom properties (design tokens) "
                     "and reference them with var(--name).")


DECL = re.compile(r"([-\w]+)\s*:\s*([^;{}]+)")


def parse_decls(body, base):
    return [(m.group(1).lower(), m.group(2), base + m.start(1))
            for m in DECL.finditer(body)]


def parse_css(css, base):
    out = []
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        sel = m.group(1).strip()
        if sel.startswith("@") and "{" in sel:
            continue
        out.append((sel, parse_decls(m.group(2), base + m.start(2))))
    return out


def parse_jsx_styles(text):
    out = []
    for m in re.finditer(r"style\s*=\s*\{\{([^{}]*)\}\}", text):
        decls = []
        for e in re.finditer(r"([A-Za-z_$][\w$]*|['\"][\w-]+['\"])\s*:\s*([^,\n]+)",
                             m.group(1)):
            key = e.group(1).strip("'\"")
            prop = re.sub(r"([A-Z])", lambda c: "-" + c.group(1).lower(), key)
            val = e.group(2).strip().strip("'\"` ")
            if re.fullmatch(r"\d*\.?\d+", val) and prop in (
                    "font-size", "width", "min-width"):
                val += "px"
            decls.append((prop, val, m.start(1) + e.start(1)))
        out.append(("", decls))
    return out


# -------------------------------------------------------------------- main

def collect(path, excludes):
    def excluded(p):
        rel = os.path.relpath(p, path if os.path.isdir(path) else os.path.dirname(path) or ".")
        parts = rel.split(os.sep)
        for g in excludes:
            if fnmatch.fnmatch(rel, g) or fnmatch.fnmatch(os.path.basename(p), g) \
                    or any(fnmatch.fnmatch(x, g) for x in parts):
                return True
        return False

    if os.path.isfile(path):
        return [path]
    files = []
    for root, dirs, names in os.walk(path):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for n in sorted(names):
            p = os.path.join(root, n)
            if n.lower().endswith(EXTS) and not excluded(p):
                files.append(p)
    return files


DARK_RE = re.compile(r"prefers-color-scheme|color-scheme\s*:[^;{}]*dark|light-dark\(|"
                     r"color-scheme[\"']\s+content=[\"'][^\"']*dark|\[data-theme|"
                     r"(?:^|[\s,{}()>+~]|html|body|:root)\.dark(?=[\s{,>+~:\[)])|"
                     r"\bdark:[\w\[-]")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Heuristic static UI auditor.")
    ap.add_argument("path")
    ap.add_argument("--json", action="store_true", help="JSON output")
    ap.add_argument("--strict", action="store_true", help="warnings also fail")
    ap.add_argument("--exclude", action="append", default=[], metavar="GLOB",
                    help="glob to skip (repeat the option for several)")
    args = ap.parse_args(argv)
    if not os.path.exists(args.path):
        sys.stderr.write("uiaudit: path does not exist: %s\n" % args.path)
        return 2
    files = collect(args.path, args.exclude)
    if not files:
        sys.stderr.write("uiaudit: warning: no .html/.htm/.css/.jsx/.tsx/.vue/.svelte "
                         "files found under %s\n" % args.path)
    au = Auditor()
    for f in files:
        au.audit_file(f)
    if files and not any(DARK_RE.search(t) for t in au.texts):
        au.add("no-dark-mode", "warning", args.path, 0,
               "No dark mode support found in scanned files",
               "Add @media (prefers-color-scheme: dark) or color-scheme / "
               "light-dark() / a [data-theme] switch.")
    order = {f: i for i, f in enumerate(files)}
    au.findings.sort(key=lambda x: (order.get(x["file"], -1), x["line"], x["rule"]))
    errors = sum(1 for x in au.findings if x["severity"] == "error")
    warnings = len(au.findings) - errors
    by_rule = {}
    for x in au.findings:
        by_rule[x["rule"]] = by_rule.get(x["rule"], 0) + 1
    summary = {"files": len(files), "errors": errors, "warnings": warnings,
               "total": len(au.findings), "by_rule": by_rule}
    if args.json:
        print(json.dumps({"summary": summary, "findings": au.findings}, indent=2))
    else:
        cur = None
        for x in au.findings:
            if x["file"] != cur:
                cur = x["file"]
                print(cur)
            print("%s:%d  %s  %s  %s" % (x["file"], x["line"], x["severity"],
                                         x["rule"], x["message"]))
            print("    fix: %s" % x["fix"])
        print("%d file(s) scanned: %d error(s), %d warning(s)" %
              (len(files), errors, warnings))
    if errors or (args.strict and (warnings or not files)):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
