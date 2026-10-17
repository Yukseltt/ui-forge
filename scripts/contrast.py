#!/usr/bin/env python3
"""WCAG 2.x contrast ratio calculator (standard library only).

Usage:
  python3 scripts/contrast.py FG BG [--json]
  python3 scripts/contrast.py --css FILE --pairs "fg:bg,fg2:bg2" [--level LEVEL] [--json]

Colors: #rgb, #rgba, #rrggbb, #rrggbbaa, rgb()/rgba() (comma or space syntax,
percentages, optional "/ alpha"), hsl()/hsla(), oklch()/oklab() (CSS Color 4:
L as 0..1 or %, C, H in deg/turn/rad/grad or unitless, optional "/ alpha";
out-of-gamut values are clipped to sRGB and a note says so) and CSS named
colors.
A foreground with alpha < 1 is composited over the background; a background
with alpha is composited over white.

CSS mode reads custom properties (--name: value;) from every block (:root,
[data-theme=dark], @media (prefers-color-scheme: dark), ...), resolves var()
references and checks each pair in every context where one of its two
properties is defined, using :root values as the fallback. light-dark(A, B)
is evaluated as A in the light context and as B in contexts whose label
mentions dark (a "light-dark() dark" context is added when the CSS defines no
dark context for the pair); each such result carries a note. light-dark() is
rejected (exit 2) in single-color mode.

--level {AA,AA-large,AAA,non-text} picks the threshold that decides the exit
code (default AA). Exit codes: 0 pass, 1 fail, 2 usage or parse error.
"""
import argparse
import json
import math
import re
import sys

THRESHOLDS = [
    ("aa_normal", "AA normal text", 4.5),
    ("aa_large", "AA large text", 3.0),
    ("aaa_normal", "AAA normal text", 7.0),
    ("aaa_large", "AAA large text", 4.5),
    ("non_text", "Non-text UI (1.4.11)", 3.0),
]
LEVELS = {"AA": 4.5, "AA-large": 3.0, "AAA": 7.0, "non-text": 3.0}

NAMED = {
    "black": (0, 0, 0), "white": (255, 255, 255), "red": (255, 0, 0),
    "lime": (0, 255, 0), "green": (0, 128, 0), "blue": (0, 0, 255),
    "yellow": (255, 255, 0), "cyan": (0, 255, 255), "aqua": (0, 255, 255),
    "magenta": (255, 0, 255), "fuchsia": (255, 0, 255), "gray": (128, 128, 128),
    "grey": (128, 128, 128), "silver": (192, 192, 192), "maroon": (128, 0, 0),
    "olive": (128, 128, 0), "purple": (128, 0, 128), "teal": (0, 128, 128),
    "navy": (0, 0, 128), "orange": (255, 165, 0), "pink": (255, 192, 203),
    "brown": (165, 42, 42), "gold": (255, 215, 0), "indigo": (75, 0, 130),
    "violet": (238, 130, 238), "darkgray": (169, 169, 169),
    "darkgrey": (169, 169, 169), "lightgray": (211, 211, 211),
    "lightgrey": (211, 211, 211), "dimgray": (105, 105, 105),
    "dimgrey": (105, 105, 105), "whitesmoke": (245, 245, 245),
    "rebeccapurple": (102, 51, 153),
}


class ColorError(ValueError):
    """Raised for unparseable colors and unresolvable CSS values."""


# ---------------------------------------------------------------- parsing

def _num(tok, pct_scale=None):
    """Parse a number or percentage; percentages map onto pct_scale."""
    tok = tok.strip()
    try:
        if tok.endswith("%"):
            if pct_scale is None:
                raise ColorError("unexpected percentage %r" % tok)
            return float(tok[:-1]) / 100.0 * pct_scale
        return float(tok)
    except ValueError:
        raise ColorError("invalid number %r" % tok)


def _alpha(tok):
    return min(1.0, max(0.0, _num(tok, 1.0)))


def _hsl_to_rgb(h, s, l):
    h = (h % 360) / 360.0
    s = min(1.0, max(0.0, s))
    l = min(1.0, max(0.0, l))
    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q

    def chan(t):
        t %= 1.0
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p

    return tuple(chan(h + o) * 255 for o in (1 / 3, 0, -1 / 3))


def _hue(tok):
    tok = tok.strip()
    if tok == "none":
        return 0.0
    if tok.endswith("deg"):
        return _num(tok[:-3])
    if tok.endswith("turn"):
        return _num(tok[:-4]) * 360
    if tok.endswith("grad"):
        return _num(tok[:-4]) * 0.9
    if tok.endswith("rad"):
        return math.degrees(_num(tok[:-3]))
    return _num(tok)


def _ok_comp(tok, pct_scale):
    return 0.0 if tok.strip() == "none" else _num(tok, pct_scale)


def _oklab_to_rgb(L, a, b):
    """OKLab -> gamma sRGB 0..255; returns (r, g, b, clipped)."""
    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    lin = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
           -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
           -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)
    clipped = any(c < -1e-4 or c > 1 + 1e-4 for c in lin)
    out = []
    for c in lin:
        c = min(1.0, max(0.0, c))
        g = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        out.append(g * 255.0)
    return out[0], out[1], out[2], clipped


def _parse_oklab(func, body, raw):
    parts = [p for p in re.split(r"[,\s/]+", body.strip()) if p]
    if len(parts) not in (3, 4):
        raise ColorError("%s() needs 3 or 4 components: %r" % (func, raw))
    a = _alpha(parts[3]) if len(parts) == 4 else 1.0
    L = min(1.0, max(0.0, _ok_comp(parts[0], 1.0)))
    if func == "oklch":
        C = max(0.0, _ok_comp(parts[1], 0.4))
        h = math.radians(_hue(parts[2]))
        x, y = C * math.cos(h), C * math.sin(h)
    else:
        x, y = _ok_comp(parts[1], 0.4), _ok_comp(parts[2], 0.4)
    r, g, b, clipped = _oklab_to_rgb(L, x, y)
    return (r, g, b, a), clipped


def parse_color(text):
    """Return (r, g, b, a) with r/g/b in 0..255 and a in 0..1."""
    return parse_color_notes(text)[0]


def parse_color_notes(text):
    """Return ((r, g, b, a), notes); notes mention gamut clipping."""
    raw = text
    s = text.strip().lower()
    if not s:
        raise ColorError("empty color value")
    if s == "transparent":
        raise ColorError("'transparent' is not a usable text/background color")
    if s.startswith("light-dark("):
        raise ColorError("light-dark() is only supported with --css FILE "
                         "(it needs a light or dark context): %r" % raw)
    if s in NAMED:
        r, g, b = NAMED[s]
        return (float(r), float(g), float(b), 1.0), []
    if s.startswith("#"):
        h = s[1:]
        if not re.fullmatch(r"[0-9a-f]+", h) or len(h) not in (3, 4, 6, 8):
            raise ColorError("invalid hex color %r" % raw)
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        vals = [int(h[i:i + 2], 16) for i in range(0, len(h), 2)]
        a = vals[3] / 255.0 if len(vals) == 4 else 1.0
        return (float(vals[0]), float(vals[1]), float(vals[2]), a), []
    m = re.fullmatch(r"(oklch|oklab)\((.*)\)", s)
    if m:
        col, clipped = _parse_oklab(m.group(1), m.group(2), raw)
        return col, (["clipped to sRGB gamut"] if clipped else [])
    m = re.fullmatch(r"(rgba?|hsla?)\((.*)\)", s)
    if not m:
        raise ColorError("unknown color %r" % raw)
    func, body = m.group(1), m.group(2)
    parts = [p for p in re.split(r"[,\s/]+", body.strip()) if p]
    if len(parts) not in (3, 4):
        raise ColorError("%s() needs 3 or 4 components: %r" % (func, raw))
    a = _alpha(parts[3]) if len(parts) == 4 else 1.0
    if func.startswith("rgb"):
        ch = [min(255.0, max(0.0, _num(p, 255.0))) for p in parts[:3]]
        return (ch[0], ch[1], ch[2], a), []
    hue = re.sub(r"(deg)$", "", parts[0])
    if hue.endswith("turn"):
        h = _num(hue[:-4]) * 360
    elif hue.endswith("grad"):
        h = _num(hue[:-4]) * 0.9
    elif hue.endswith("rad"):
        h = math.degrees(_num(hue[:-3]))
    else:
        h = _num(hue)
    r, g, b = _hsl_to_rgb(h, _num(parts[1], 1.0), _num(parts[2], 1.0))
    return (r, g, b, a), []


# ----------------------------------------------------------- WCAG maths

def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    r, g, b = rgb[:3]
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast_ratio(rgb1, rgb2):
    l1, l2 = luminance(rgb1), luminance(rgb2)
    if l1 < l2:
        l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)


def _over(fg, bg):
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


def effective_colors(fg_text, bg_text):
    """Return (fg_rgba, bg_rgba, notes) after alpha compositing."""
    fg, n1 = parse_color_notes(fg_text)
    bg, n2 = parse_color_notes(bg_text)
    notes = n1 + [n for n in n2 if n not in n1]
    if bg[3] < 1:
        bg = _over(bg, (255.0, 255.0, 255.0, 1.0))
        notes.append("background alpha composited over white")
    if fg[3] < 1:
        fg = _over(fg, bg)
        notes.append("foreground alpha composited over background")
    return fg, bg, notes


def evaluate(fg_text, bg_text):
    fg, bg, notes = effective_colors(fg_text, bg_text)
    ratio = contrast_ratio(fg, bg)
    results = {key: {"threshold": th, "pass": ratio >= th}
               for key, _, th in THRESHOLDS}
    return {"foreground": fg_text.strip(), "background": bg_text.strip(),
            "ratio": ratio, "ratio_display": fmt_ratio(ratio),
            "notes": notes, "results": results}


def fmt_ratio(ratio):
    """Round to 2 decimals, but never round up across a WCAG threshold."""
    shown = round(ratio, 2)
    if any(ratio < th <= shown for _, _, th in THRESHOLDS):
        shown = math.floor(ratio * 100 + 1e-9) / 100.0
    return "%.2f:1" % shown


# ------------------------------------------------------------- CSS mode

def _strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def parse_css_properties(css):
    """Return an ordered list of (context_label, {name: value}).

    The first entry is always the root ("light") context.
    """
    css = _strip_comments(css)
    contexts = {"light": {}}
    order = ["light"]
    stack = []  # list of preludes
    buf = ""
    for ch in css:
        if ch == "{":
            stack.append(" ".join(buf.split()))
            buf = ""
        elif ch == "}":
            _decls(buf, stack, contexts, order)
            buf = ""
            if stack:
                stack.pop()
        elif ch == ";":
            _decls(buf, stack, contexts, order)
            buf = ""
        else:
            buf += ch
    return [(k, contexts[k]) for k in order]


def _decls(buf, stack, contexts, order):
    m = re.match(r"\s*(--[^\s:]+)\s*:\s*(.*?)\s*$", buf, flags=re.S)
    if not m or not stack:
        return
    media = [p for p in stack if p.startswith("@")]
    sels = [p for p in stack if not p.startswith("@")]
    sel = sels[-1] if sels else ""
    if not media and sel.replace(" ", "") in (":root", "html", ":root,html", "html,:root"):
        label = "light"
    else:
        label = " ".join(media + ([sel] if sel else []))
    if label not in contexts:
        contexts[label] = {}
        order.append(label)
    contexts[label][m.group(1)] = " ".join(m.group(2).split())


def _find_var(value):
    """Locate the first var(...) call; return (start, end, name, fallback)."""
    i = value.find("var(")
    if i < 0:
        return None
    depth, j, comma = 0, i + 3, None
    while j < len(value):
        c = value[j]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                break
        elif c == "," and depth == 1 and comma is None:
            comma = j
        j += 1
    if depth != 0:
        raise ColorError("unbalanced var() in %r" % value)
    inner_end = j
    if comma is None:
        return i, j + 1, value[i + 4:inner_end].strip(), None
    return i, j + 1, value[i + 4:comma].strip(), value[comma + 1:inner_end].strip()


def resolve_value(value, props, stack=()):
    found = _find_var(value)
    while found:
        start, end, name, fallback = found
        if name in stack:
            raise ColorError("cycle in var() references: %s" %
                             " -> ".join(list(stack) + [name]))
        if name in props:
            repl = resolve_value(props[name], props, tuple(stack) + (name,))
        elif fallback is not None:
            repl = resolve_value(fallback, props, tuple(stack))
        else:
            raise ColorError("custom property %s is not defined" % name)
        value = value[:start] + repl + value[end:]
        found = _find_var(value)
    return value.strip()


def _norm(name):
    name = name.strip()
    return name if name.startswith("--") else "--" + name


def _split_light_dark(value, dark):
    """Replace every light-dark(A, B) by A (light) or B (dark).

    Returns (new_value, used).
    """
    used = False
    while True:
        i = value.lower().find("light-dark(")
        if i < 0:
            return value.strip(), used
        depth, j, comma = 0, i + 10, None
        while j < len(value):
            c = value[j]
            if c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    break
            elif c == "," and depth == 1 and comma is None:
                comma = j
            j += 1
        if depth != 0 or comma is None:
            raise ColorError("malformed light-dark() in %r" % value)
        pick = value[comma + 1:j] if dark else value[i + 11:comma]
        value = value[:i] + pick.strip() + value[j + 1:]
        used = True


def check_css(css, pairs):
    contexts = parse_css_properties(css)
    base = contexts[0][1]
    entries = []
    for fg_name, bg_name in pairs:
        fg_name, bg_name = _norm(fg_name), _norm(bg_name)
        known = set()
        for _, props in contexts:
            known.update(props)
        for n in (fg_name, bg_name):
            if n not in known:
                raise ColorError("custom property %s not found in CSS file" % n)
        for label, props in contexts:
            if fg_name not in props and bg_name not in props:
                continue
            merged = dict(base)
            merged.update(props)
            if fg_name not in merged or bg_name not in merged:
                continue  # one side has no value in this context (no :root fallback)
            fg_raw = resolve_value("var(%s)" % fg_name, merged)
            bg_raw = resolve_value("var(%s)" % bg_name, merged)
            variants = [(label, "dark" in label.lower())]
            if variants[0][1] is False and "light-dark(" in (fg_raw + bg_raw).lower():
                variants.append(("light-dark() dark", True))
            for ctx, dark in variants:
                if ctx != label and any(
                        "dark" in l.lower() and (fg_name in p or bg_name in p)
                        for l, p in contexts):
                    continue
                fg_val, u1 = _split_light_dark(fg_raw, dark)
                bg_val, u2 = _split_light_dark(bg_raw, dark)
                try:
                    res = evaluate(fg_val, bg_val)
                except ColorError as e:
                    raise ColorError("%s (in %s:%s, context %s)" %
                                     (e, fg_name, bg_name, ctx))
                if u1 or u2:
                    res["notes"].append("light-dark() evaluated as the %s value"
                                        % ("dark" if dark else "light"))
                res.update({"pair": "%s:%s" % (fg_name, bg_name), "context": ctx})
                entries.append(res)
    return entries


# ------------------------------------------------------------------ CLI

def _mark(ok):
    return "pass" if ok else "FAIL"


def _levels_line(res):
    r = res["results"]
    return "AA %s | AA-large %s | AAA %s | AAA-large %s | non-text %s" % (
        _mark(r["aa_normal"]["pass"]), _mark(r["aa_large"]["pass"]),
        _mark(r["aaa_normal"]["pass"]), _mark(r["aaa_large"]["pass"]),
        _mark(r["non_text"]["pass"]))


def build_parser():
    p = argparse.ArgumentParser(
        prog="contrast.py", description="WCAG 2.x contrast ratio calculator.")
    p.add_argument("colors", nargs="*", metavar="COLOR",
                   help="FG BG (not used with --css)")
    p.add_argument("--css", metavar="FILE", help="CSS file with custom properties")
    p.add_argument("--pairs", help='comma list "fg:bg,fg2:bg2" (with --css)')
    p.add_argument("--level", choices=sorted(LEVELS), default="AA",
                   help="threshold deciding the exit code (default AA)")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    threshold = LEVELS[args.level]
    try:
        if args.css:
            if args.colors or not args.pairs:
                parser.error("--css requires --pairs and no positional colors")
            pairs = []
            for item in args.pairs.split(","):
                if not item.strip():
                    continue
                if item.count(":") != 1:
                    raise ColorError("bad pair %r, expected fg:bg" % item)
                a, b = item.split(":")
                pairs.append((a, b))
            if not pairs:
                parser.error("--pairs is empty")
            try:
                with open(args.css, encoding="utf-8") as fh:
                    css = fh.read()
            except OSError as e:
                raise ColorError("cannot read %s: %s" % (args.css, e))
            entries = check_css(css, pairs)
            for e in entries:
                e["passes_level"] = e["ratio"] >= threshold
            ok = all(e["passes_level"] for e in entries)
            if args.json:
                print(json.dumps({"mode": "css", "level": args.level,
                                  "threshold": threshold, "pass": ok,
                                  "pairs": entries}, indent=2))
            else:
                for e in entries:
                    print("[%s] %s  %s on %s  %s  %s" % (
                        e["context"], e["pair"], e["foreground"],
                        e["background"], e["ratio_display"], _levels_line(e)))
                    for n in e["notes"]:
                        print("  note: " + n)
                print("%s (level %s, >= %.1f)" % ("PASS" if ok else "FAIL",
                                                  args.level, threshold))
            return 0 if ok else 1
        if len(args.colors) != 2:
            parser.error("expected FG and BG colors (or --css FILE --pairs ...)")
        res = evaluate(args.colors[0], args.colors[1])
        ok = res["ratio"] >= threshold
        if args.json:
            out = dict(res)
            out.update({"mode": "colors", "level": args.level,
                        "threshold": threshold, "pass": ok})
            print(json.dumps(out, indent=2))
        else:
            print(res["ratio_display"])
            for n in res["notes"]:
                print("note: " + n)
            for key, label, th in THRESHOLDS:
                print("%-22s (%.1f)  %s" % (label, th,
                                           _mark(res["results"][key]["pass"])))
        return 0 if ok else 1
    except ColorError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
