# SVG kit for Azariyas Mekonen's GitHub profile cards:
# Addis Obsidian & Gold precision-engineering design system, embedded subset fonts, and vector components.
import base64, io, json, os
from collections import defaultdict
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont
from fontTools import subset

HERE = os.path.dirname(os.path.abspath(__file__))
TOK = json.load(open(os.path.join(HERE, "tokens.json"), encoding="utf8"))

FONTS = {  # key: (family, weight, file)
    "f500": ("OS", 600, "OpenSans-Semibold.ttf"),
    "f600": ("OS", 700, "OpenSans-Bold.ttf"),
    "f700": ("OS", 800, "OpenSans-ExtraBold.ttf"),
    "m400": ("DM", 400, "DMMono-400.ttf"),
    "m500": ("DM", 500, "DMMono-500.ttf"),
}
_tt = {k: TTFont(os.path.join(HERE, "fonts", f)) for k, (_, _, f) in FONTS.items()}


def text_width(s, font, size):
    tt = _tt[font]
    cmap = tt.getBestCmap()
    hmtx = tt["hmtx"]
    upm = tt["head"].unitsPerEm
    w = 0
    for ch in s:
        g = cmap.get(ord(ch))
        w += hmtx[g][0] if g else upm * 0.55
    return w * size / upm


def wrap(s, font, size, maxw):
    words, lines, cur = s.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_width(t, font, size) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _subset_b64(font_key, chars):
    path = os.path.join(HERE, "fonts", FONTS[font_key][2])
    f = TTFont(path, recalcTimestamp=False)   # keep deterministic bytes across nightly runs
    opts = subset.Options()
    opts.layout_features = ["kern", "liga"]
    flavor = "woff2"
    try:
        import brotli
    except ImportError:
        flavor = "woff"
    opts.flavor = flavor
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(chars)) + " ")
    sub.subset(f)
    buf = io.BytesIO()
    f.flavor = flavor
    f.save(buf)
    return base64.b64encode(buf.getvalue()).decode(), flavor


def mix(a, b, t):
    """t of colour a over colour b (both #rrggbb), like CSS color-mix."""
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02x}" for x, y in zip(a, b))


def img_b64(path, mime=None):
    with open(path, "rb") as f:
        data = f.read()
    mime = mime or {"png": "image/png", "webp": "image/webp", "jpg": "image/jpeg"}[path.rsplit(".", 1)[1]]
    return f"data:{mime};base64," + base64.b64encode(data).decode()


class Svg:
    def __init__(self, w, h, theme, label):
        self.w, self.h, self.theme, self.label = w, h, theme, label
        self.c = TOK["color"][theme]
        self.parts, self.defs, self.css = [], [], []
        self.used = defaultdict(set)
        self._id = 0
        self.min_size = 999
        self.overflow = []

    def uid(self, p="i"):
        self._id += 1
        return f"{p}{self._id}"

    def col(self, k):
        return self.c.get(k, k)

    def add(self, s):
        self.parts.append(s)

    def _track(self, s, x, font, size, anchor="start"):
        w = text_width(s, font, size)
        left = x - w if anchor == "end" else x - w / 2 if anchor == "middle" else x
        if left < -0.5 or left + w > self.w + 0.5:
            self.overflow.append(s)
        self.min_size = min(self.min_size, size)

    def text(self, x, y, s, font="f700", size=16, fill="text", anchor="start", cls="", extra=""):
        self.used[font].update(s)
        self._track(s, x, font, size, anchor)
        fam, wt, _ = FONTS[font]
        c = f' class="{cls}"' if cls else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-weight="{wt}" font-size="{size}" '
                 f'fill="{self.col(fill)}" text-anchor="{anchor}"{c} {extra}>{escape(s)}</text>')
        return text_width(s, font, size)

    def tspans(self, x, y, runs, font="m400", size=15, extra=""):
        """runs: list of (text, fill, font or None); one line of mixed colours."""
        fam, wt, _ = FONTS[font]
        out = []
        self._track("".join(t for t, _, _ in runs), x, font, size)
        for t, fill, f in runs:
            f = f or font
            self.used[f].update(t)
            out.append(f'<tspan font-weight="{FONTS[f][1]}" fill="{self.col(fill)}">{escape(t)}</tspan>')
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" xml:space="preserve" {extra}>{"".join(out)}</text>')

    def rect(self, x, y, w, h, fill="card", r=0, stroke=None, sw=1.5, extra=""):
        s = f' stroke="{self.col(stroke)}" stroke-width="{sw}"' if stroke else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{self.col(fill)}"{s} {extra}/>')

    def board(self, x=1, y=1, w=None, h=None, dots=True, stroke=True):
        """Architectural blueprint canvas with fine hairline grid and corner registration brackets."""
        w = w or self.w - 2
        h = h or self.h - 2
        pid = self.uid("grid")
        if dots:
            gcol = self.col("muted")
            op = 0.09 if self.theme == "light" else 0.08
            self.defs.append(
                f'<pattern id="{pid}" width="28" height="28" patternUnits="userSpaceOnUse">'
                f'<path d="M28 0H0V28" fill="none" stroke="{gcol}" stroke-width="0.7" opacity="{op}"/>'
                f'<circle cx="0" cy="0" r="1" fill="{gcol}" opacity="{op * 1.8:.2f}"/>'
                f'</pattern>'
            )
        self.rect(x, y, w, h, "bg", 14, "border" if stroke else None, 1.5)
        if dots:
            self.add(f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" rx="13" fill="url(#{pid})"/>')
        if stroke:
            pop = self.col("pop")
            x1, y1 = x + 12, y + 12
            x2, y2 = x + w - 12, y + h - 12
            self.add(
                f'<path d="M{x1} {y1 + 8}V{y1}H{x1 + 8} M{x2 - 8} {y2}H{x2}V{y2 - 8}" '
                f'fill="none" stroke="{pop}" stroke-width="1.8" stroke-linecap="round" opacity="0.75"/>'
            )

    def card(self, x, y, w, h, fill="card", r=12, shadow=0, sw=1.5, rot=0, dashed=False, extra=""):
        g = f'<g transform="rotate({rot} {x + w / 2:.1f} {y + h / 2:.1f})">' if rot else "<g>"
        self.add(g)
        if shadow:
            self.rect(x + shadow, y + shadow, w, h, "line", r)
        d = ' stroke-dasharray="6 4"' if dashed else ""
        self.rect(x, y, w, h, fill, r, "border", sw, d + extra)
        self.add("</g>")

    def chip(self, x, y, label, fill="card", font="m500", size=11, h=22, pad=8, sw=1.5, r=6, shadow=0, tcol="text"):
        w = text_width(label, font, size) + pad * 2
        if shadow:
            self.rect(x + shadow, y + shadow, w, h, "line", r)
        self.rect(x, y, w, h, fill, r, "border", sw)
        self.text(x + w / 2, y + h / 2 + size * 0.36, label, font, size, tcol, "middle")
        return w

    def pill(self, x, y, label, fill="go", tcol=None, size=11):
        tcol = tcol or ("#062b16" if fill == "go" else "text")
        return self.chip(x, y, label, fill, "m500", size, 22, 10, 1.5, 99, 0, tcol)

    def zlogo(self, x, y, s):
        """Azariyas geometric cyber-systems 'A' emblem."""
        k = s / 48
        bg = "#0f172a"
        gold = "#f5b731"
        mint = "#10b981"
        ink = "#f8fafc"
        self.add(
            f'<g transform="translate({x} {y}) scale({k:.3f})">'
            f'<rect x="2" y="2" width="44" height="44" rx="11" fill="{bg}" stroke="{gold}" stroke-width="2.2"/>'
            f'<path d="M13 36 L24 10 L35 36" fill="none" stroke="{ink}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M17.5 27.5 H30.5" fill="none" stroke="{gold}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<circle cx="24" cy="10" r="2.6" fill="{mint}"/>'
            f'</g>'
        )

    alogo = zlogo

    def project_icon(self, kind, x, y, s):
        """Custom crisp vector emblem for each flagship project."""
        k = s / 48
        ink = self.col("text")
        pop = self.col("pop")
        go = self.col("go")
        panel = self.col("bg")
        bd = self.col("border")
        inner = ""
        if kind == "adera-ai":
            inner = (
                f'<line x1="15" y1="16" x2="24" y2="24" stroke="{ink}" stroke-width="2"/>'
                f'<line x1="33" y1="16" x2="24" y2="24" stroke="{ink}" stroke-width="2"/>'
                f'<line x1="24" y1="24" x2="24" y2="35" stroke="{pop}" stroke-width="2.4"/>'
                f'<circle cx="15" cy="16" r="4" fill="{go}" stroke="{ink}" stroke-width="1.8"/>'
                f'<circle cx="33" cy="16" r="4" fill="{pop}" stroke="{ink}" stroke-width="1.8"/>'
                f'<circle cx="24" cy="24" r="4.5" fill="{panel}" stroke="{ink}" stroke-width="2"/>'
                f'<circle cx="24" cy="35" r="3.5" fill="{go}" stroke="{ink}" stroke-width="1.8"/>'
            )
        elif kind == "rage-baiter":
            inner = (
                f'<rect x="12" y="21" width="3.5" height="6" rx="1.7" fill="{ink}"/>'
                f'<rect x="18" y="15" width="3.5" height="18" rx="1.7" fill="{pop}"/>'
                f'<rect x="24" y="11" width="3.5" height="26" rx="1.7" fill="{go}"/>'
                f'<rect x="30" y="17" width="3.5" height="14" rx="1.7" fill="{pop}"/>'
                f'<rect x="36" y="21" width="3.5" height="6" rx="1.7" fill="{ink}"/>'
            )
        elif kind == "owen":
            inner = (
                f'<path d="M13 17 L21 24 L13 31" fill="none" stroke="{pop}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<line x1="24" y1="31" x2="35" y2="31" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
                f'<circle cx="33" cy="16" r="3.5" fill="{go}"/>'
            )
        else:  # adwactf
            inner = (
                f'<path d="M24 10 L35 14.5 V23 C35 30.5 29.8 35.5 24 38 C18.2 35.5 13 30.5 13 23 V14.5 Z" '
                f'fill="none" stroke="{ink}" stroke-width="2.4" stroke-linejoin="round"/>'
                f'<path d="M20 31 V17 L30 20.5 L20 24" fill="{pop}" stroke="{pop}" stroke-width="1.8" stroke-linejoin="round"/>'
            )
        self.add(
            f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f})">'
            f'<rect x="1" y="1" width="46" height="46" rx="11" fill="{panel}" stroke="{bd}" stroke-width="1.8"/>'
            f'{inner}</g>'
        )

    def image(self, x, y, w, h, href, r=0, stroke=True, pixel=False):
        cid = self.uid("clip")
        self.defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>')
        st = ' style="image-rendering:pixelated"' if pixel else ""
        self.add(f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="{href}" clip-path="url(#{cid})" preserveAspectRatio="xMidYMid slice"{st}/>')
        if stroke:
            self.rect(x, y, w, h, "none", r, "border", 1.5)

    def render(self):
        faces = []
        for k, chars in self.used.items():
            fam, wt, _ = FONTS[k]
            b64, flavor = _subset_b64(k, chars)
            faces.append(f"@font-face{{font-family:{fam};font-weight:{wt};src:url(data:font/{flavor};base64,{b64}) format('{flavor}')}}")
        css = "".join(faces) + "".join(self.css)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
                f'role="img" aria-label="{escape(self.label)}"><title>{escape(self.label)}</title>'
                f'<defs><style>{css}</style>{"".join(self.defs)}</defs>{"".join(self.parts)}</svg>')

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf8") as f:
            f.write(self.render())
