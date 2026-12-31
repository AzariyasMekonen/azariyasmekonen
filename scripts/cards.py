# Draws Azariyas Mekonen's GitHub profile cards in the Addis Obsidian & Gold precision-engineering theme.
# Desktop boards are 880 wide, phone variants 440, project cards 440, video tiles 292.
import os
from datetime import date

from svgkit import Svg, text_width, wrap

THEMES = ("light", "dark")
NBSP = " "


def fmt(n):
    return f"{n:,}"


def short_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b')}"


def long_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


def fit_size(text, font, size, maxw, floor):
    """The largest size from `size` down to `floor` where the text fits maxw."""
    while size > floor and text_width(text, font, size) > maxw:
        size -= 1
    return size


# ---------------------------------------------------------------- shared pieces
def challenge_view(c):
    if not c or c.get("state") == "none":
        return None
    t, tg, cnt, day, days = c["title"], c.get("target"), c.get("count"), c["day"], c["days"]
    live = c["state"] == "active"
    plat = c.get("platform") or {}
    phrase = t
    if tg and plat.get("name") and plat.get("label") and t == f"Road to {tg['n']:,} on {plat['name']}":
        phrase = f"Road to {tg['n']:,} {plat['label']} on {plat['name']}"
    v = {"live": live, "title": t, "day": day, "days": days}
    if tg and cnt is not None:
        v["count"], v["pct"] = f"{fmt(cnt)} / {fmt(tg['n'])}", cnt / tg["n"]
        if live:
            v["note"] = f"day {day} of {days}, until {short_date(c['end'])}"
            v["alt"] = f"{t}: {fmt(cnt)} of {fmt(tg['n'])}."
            v["now"] = (phrase, f"{fmt(cnt)} after day {day} of {days}" if day else f"{fmt(cnt)} at the start, day 0 of {days}")
        else:
            v["note"] = "finished"
            v["alt"] = f"{t}: finished at {fmt(cnt)}."
            v["now"] = (phrase, f"finished at {fmt(cnt)}")
    elif live:
        v["count"], v["pct"], v["note"] = f"day {day} of {days}", day / days, f"until {short_date(c['end'])}"
        v["alt"] = f"{t}: day {day} of {days}."
        v["now"] = (t, f"day {day} of {days}")
    else:
        v["count"], v["pct"], v["note"] = f"{days} days", 1.0, "finished"
        v["alt"] = f"{t}: finished."
        v["now"] = (t, "finished")
    v["now_word"] = "Now" if live else "Last challenge"
    return v


PULSE_CSS = ("@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}.pulse{animation:pulse 1.8s ease-in-out infinite}"
             "@media (prefers-reduced-motion:reduce){.pulse{animation:none}}")


def status_pill_tag(s, x, y, text, fill="pop", tcol="on-pop", live=False):
    """Crisp engineering badge with optional pulsing status dot."""
    pad_l = 24 if live else 12
    w = pad_l + text_width(text, "m500", 15) + 12
    s.rect(x, y, w, 30, fill, 8, "border", 1.5)
    if live:
        cls = ' class="pulse"'
        s.add(f'<circle cx="{x + 13}" cy="{y + 15}" r="4" fill="{s.col("go")}"{cls}/>')
        s.css.append(PULSE_CSS)
    s.text(x + pad_l, y + 20, text, "m500", 15, tcol)
    return w


TAGS = [("AI platforms", "lx"), ("cloud & systems", "rd"), ("security / CTF", "li"), ("full-stack", "x")]


def name_line(s, x, base, size, name="Azariyas"):
    """'Hi, I'm Azariyas' with a clean Abyssinian gold underline accent under the name."""
    w1 = text_width("Hi, I'm ", "f700", size)
    wz = text_width(name, "f700", size)
    s.text(x, base, f"Hi, I'm {name}", "f700", size)
    s.rect(x + w1, base + 7, wz, 5, "pop", 2.5)


def hero_label(P, data):
    name = P.get("name", "Azariyas")
    return f"Hi, I'm {name}. {P['tagline']['value']}"


BANNER_2027_ALT = "Happy New Year 2027! Here's to shipping bold ideas and clean systems."


def draw_sparkle(s, cx, cy, r, fill):
    """Draw a sharp 4-point star sparkle."""
    ir = r * 0.28
    d = (
        f"M{cx:.1f} {cy - r:.1f} "
        f"L{cx + ir:.1f} {cy - ir:.1f} L{cx + r:.1f} {cy:.1f} "
        f"L{cx + ir:.1f} {cy + ir:.1f} L{cx:.1f} {cy + r:.1f} "
        f"L{cx - ir:.1f} {cy + ir:.1f} L{cx - r:.1f} {cy:.1f} "
        f"L{cx - ir:.1f} {cy - ir:.1f} Z"
    )
    s.add(f'<path d="{d}" fill="{s.col(fill)}"/>')


def draw_2027_badge(s, x, y, w, h, font_size, radius=10):
    """Draw the Abyssinian gold 2027 year emblem."""
    cx, cy = x + w / 2, y + h / 2
    s.rect(x, y, w, h, "pop", radius)
    s.rect(x + 4, y + 4, w - 8, h - 8, "none", max(4, radius - 3), "on-pop", 1.2, extra='opacity="0.25"')
    s.text(cx, cy + font_size * 0.35, "2027", "f700", font_size, "on-pop", "middle")


def draw_new_year_heading(s, x, base, size):
    """Draw 'Happy New Year!' with a clean gold accent underline."""
    lead = "Happy "
    tail = "New Year!"
    w1 = text_width(lead, "f700", size)
    w2 = text_width(tail, "f700", size)
    s.text(x, base, lead + tail, "f700", size)
    s.rect(x + w1, base + 6, w2, 4.5, "pop", 2)


def banner_2027(t):
    """Draw the desktop Happy New Year 2027 architectural banner."""
    s = Svg(880, 136, t, BANNER_2027_ALT)
    s.board()
    draw_2027_badge(s, 30, 32, 142, 72, 42, radius=10)
    x0 = 198
    draw_new_year_heading(s, x0, 62, 34)
    s.text(x0, 98, "Shipping bold ideas and clean systems in 2027", "f500", 17, "muted")
    draw_sparkle(s, 706, 40, 11, "pop")
    draw_sparkle(s, 838, 34, 8, "go")
    draw_sparkle(s, 684, 96, 6.5, "muted")
    status_pill_tag(s, 718, 68, "fresh start", "li", "text", live=True)
    return s


# ---------------------------------------------------------------- hero
def hero(t, data, P):
    name = P.get("name", "Azariyas")
    s = Svg(880, 236, t, hero_label(P, data))
    s.board()
    s.zlogo(36, 42, 102)
    x0 = 166
    name_line(s, x0, 98, 48, name)
    tag = P["tagline"]["value"]
    s.text(x0, 142, tag, "f500", fit_size(tag, "f500", 19, 880 - x0 - 40, 16), "muted")
    cx = x0
    for lab, fill in TAGS:
        cx += s.chip(cx, 166, lab, fill, "f600", 15, 30, 12, 1.5, 8, 0) + 10
    dom = P.get("domain", "github.com")
    dw = text_width(dom, "m500", 15) + 36
    status_pill_tag(s, 880 - 30 - dw, 32, dom, "card", "text", live=True)
    return s


# ---------------------------------------------------------------- badges
def badge(t, label, handle, fill, icon=None):
    w = 24 + (28 if icon else 0) + text_width(label, "f600", 16) + (12 + text_width(handle, "m400", 15) if handle else 0) + 14
    s = Svg(int(w) + 4, 44, t, f"{label} {handle}".strip())
    s.rect(1, 2, w, 40, "card", 10, "border", 1.5)
    s.rect(1, 2, 6, 40, fill, 3)
    x = 16
    if icon == "play":
        s.rect(x, 13, 22, 18, fill, 5, "border", 1.2)
        s.add(f'<path d="M{x + 8} 17 L{x + 15} 22 L{x + 8} 27 Z" fill="{s.col("text")}"/>')
        x += 30
    x += s.text(x, 27, label, "f600", 16) + 10
    if handle:
        s.text(x, 27, handle, "m400", 15, "muted")
    return s


# ---------------------------------------------------------------- whoami terminal
def terminal_rows(lines, size, maxw):
    rows = []
    for line in lines:
        plain = "".join(t for t, _, _ in line) if line else ""
        if line is None or text_width(plain, "m400", size) <= maxw:
            rows.append(line)
        elif len(line) == 1:
            rows += [[(part, line[0][1], line[0][2])] for part in wrap(plain, "m400", size, maxw)]
        elif len(line) == 2:
            (p, pf, pfont), (t, tf, tfont) = line
            parts = wrap(t, "m400", size, maxw - text_width(p, "m400", size))
            rows.append([(p, pf, pfont), (parts[0], tf, tfont)])
            rows += [[(" " * len(p), tf, None), (part, tf, tfont)] for part in parts[1:]]
        else:
            rows.append(line)
    return rows


def terminal_height(lines, size, lh, w, pad=24):
    rows = terminal_rows(lines, size, w - pad * 2)
    return int(40 + pad + size * 0.7 + sum(lh * 0.45 if r is None else lh for r in rows) - lh * 0.2 + pad)


def _terminal(s, x, y, w, h, title, lines, size, lh, pad=24):
    s.rect(x, y, w, h, "screen", 12, "border", 1.5)
    s.add(f'<line x1="{x}" y1="{y + 40}" x2="{x + w}" y2="{y + 40}" stroke="{s.col("border")}" stroke-width="1.5"/>')
    for i, c in enumerate(("pop", "go", "muted")):
        s.add(f'<circle cx="{x + 22 + i * 18}" cy="{y + 20}" r="5" fill="{s.col(c)}"/>')
    s.text(x + w / 2, y + 25, title, "m400", 15, "on-screen-muted", "middle")
    ly = y + 40 + pad + size * 0.7
    maxw = w - pad * 2
    for line in terminal_rows(lines, size, maxw):
        if line is None:
            ly += lh * 0.45
            continue
        s.tspans(x + pad, ly, line, "m400", size)
        ly += lh
    cx = x + pad + text_width("$ ", "m500", size)
    s.rect(cx, ly - lh - size * 0.8, size * 0.52, size * 1.05, "pop", 1, extra='class="cur"')
    s.css.append("@keyframes blink{50%{opacity:0}}.cur{animation:blink 1.1s steps(1) infinite}"
                 "@media (prefers-reduced-motion:reduce){.cur{animation:none}}")


WHOAMI_LINE = "I build AI-powered platforms, scalable systems, and developer tools."


def whoami_lines(data, P, phone=False):
    v = challenge_view(data.get("challenge"))
    now = P.get("now", [])
    user_name = P.get("name", "azariyas").lower()
    who = ([[(user_name, "on-screen", "m500"), ("  ·  software developer", "on-screen-muted", None)],
            [(P["location"]["value"], "on-screen-muted", None)]] if phone else
           [[(user_name, "on-screen", "m500"), (f"  ·  software developer  ·  {P['location']['value']}", "on-screen-muted", None)]])
    L = [
        [("$ ", "pop", "m500"), ("whoami", "on-screen", "m500")],
        *who,
        [(WHOAMI_LINE, "on-screen-muted", None)],
        None,
        [("$ ", "pop", "m500"), ("cat now.txt", "on-screen", "m500")],
    ]
    if v:
        L.append([("-> ", "go", None), (f"{v['now'][0]}: {v['now'][1]}", "on-screen-muted", None)])
    L += [[("-> ", "go", None), (n, "on-screen-muted", None)] for n in now]
    return L, now


def whoami_label(data, P):
    v = challenge_view(data.get("challenge"))
    _, now = whoami_lines(data, P)
    lead = f"{v['now_word']}: {v['now'][0]}, {v['now'][1]}. " if v else "Now: "
    user_name = P.get("name", "Azariyas")
    return f"whoami: {user_name}, software developer, {P['location']['value']}. {WHOAMI_LINE} " + lead + ". ".join(now) + "."


def whoami(t, data, P):
    L, _ = whoami_lines(data, P)
    L += [[("$ ", "pop", "m500")]]
    h = terminal_height(L, 17, 28, 824)
    s = Svg(880, h + 40, t, whoami_label(data, P))
    s.board()
    term_title = f"{P.get('name', 'azariyas').lower()}@addis-ababa: ~"
    _terminal(s, 28, 20, 824, h, term_title, L, 17, 28)
    return s


# ---------------------------------------------------------------- section labels
def label(t, title, chip, fill, chip_fill):
    s = Svg(880, 56, t, title)
    s.rect(28, 14, 5, 28, "pop", 2.5)
    tw = s.text(44, 37, title, "f700", 26)
    cw = (text_width(chip, "m500", 15) + 22) if chip else 0
    line_x1 = 44 + tw + 18
    line_x2 = 852 - (cw + 16 if chip else 0)
    if line_x2 > line_x1 + 20:
        s.add(f'<line x1="{line_x1:.1f}" y1="28" x2="{line_x2:.1f}" y2="28" stroke="{s.col("border")}" stroke-width="1.5"/>')
    if chip:
        s.chip(852 - cw, 13, chip, "card", "m500", 15, 30, 11, 1.5, 8, 0, "muted")
    return s


# ---------------------------------------------------------------- app cards
def arrow(s, x, y, size=28):
    """Subtle architectural action arrow."""
    s.rect(x, y, size, size, "bg", 8, "border", 1.5)
    c = s.col("pop")
    m = size * 0.32
    e = size - m
    s.add(f'<path d="M{x + m:.1f} {y + e:.1f} L{x + e:.1f} {y + m:.1f} M{x + m + 2:.1f} {y + m:.1f} H{x + e:.1f} V{y + e - 2:.1f}" '
          f'stroke="{c}" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def app_fact(a, data, P):
    repo = data["repos"]["repos"].get(a.get("repo", ""), {})
    mv = data["appstore"]
    parts = []
    for key in a["fact"]:
        if key == "tag" and repo.get("tag"):
            parts.append(repo["tag"])
        elif key == "downloads" and repo.get("downloads") is not None and a.get("repo"):
            parts.append(f"{fmt(repo['downloads'])} downloads")
        elif key == "stars" and repo.get("stars"):
            parts.append(f"{fmt(repo['stars'])} stars")
        elif key == "martva_downloads":
            parts.append(f"{P['martva_downloads']['value']} downloads")
        elif key == "rating":
            if mv["martva_count"] > 0:
                parts.append(f"{mv['martva_rating']:.1f} from {mv['martva_count']} ratings")
        elif key not in ("tag", "downloads", "stars"):
            parts.append(key)
    return parts


def app_label(a, parts):
    return f"{a['name']}: {a['line']} {a['status'].capitalize()}, {', '.join(parts)}."


def app(t, a, data, P):
    parts = app_fact(a, data, P)
    s = Svg(440, 296, t, app_label(a, parts))
    s.board(stroke=False)
    x, y, w, h = 14, 14, 412, 268
    s.card(x, y, w, h, "card", 12, shadow=0, sw=1.5)
    s.rect(x + 1, y + 1, w - 2, 5, a["tint"], 4)
    s.project_icon(a["id"], x + 20, y + 24, 62)
    nx = x + 98
    size = fit_size(a["name"], "f700", 26, w - 98 - 54, 22)
    s.text(nx, y + 52, a["name"], "f700", size)
    scol = "go" if a["status"] in ("active", "open source") else "pop"
    s.add(f'<circle cx="{nx + 5}" cy="{y + 72}" r="4" fill="{s.col(scol)}"/>')
    s.text(nx + 16, y + 77, a["status"], "m500", 15, "go-ink" if scol == "go" else "muted")
    arrow(s, x + w - 46, y + 22, 28)
    lines = wrap(a["line"], "f500", 17, w - 40)
    if len(lines) > 2:
        raise ValueError(f"{a['name']}: description needs {len(lines)} lines, shorten it")
    ly = y + 122
    for line in lines:
        s.text(x + 20, ly, line, "f500", 17, "muted")
        ly += 25
    cx = x + 20
    chip_w = lambda lab, p: text_width(lab, "m500", 15) + 2 * p + 2
    pad, gap = 9, 8
    if a.get("chips"):
        tot_w = sum(chip_w(lab, pad) for lab, _ in a["chips"]) + (len(a["chips"]) - 1) * gap
        if tot_w > w - 40:
            pad, gap = 7, 5
            tot_w = sum(chip_w(lab, pad) for lab, _ in a["chips"]) + (len(a["chips"]) - 1) * gap
        if tot_w > w - 40:
            pad, gap = 5, 4
    for lab, fill in a["chips"]:
        if cx + chip_w(lab, pad) > x + w - 16:
            break
        cx += s.chip(cx, y + 178, lab, fill, "m500", 15, 26, pad, 1.2, 6, 0) + gap
    text = "  ·  ".join(parts)
    while len(parts) > 1 and text_width(text, "m400", 15) > w - 40:
        parts = parts[:-1]
        text = "  ·  ".join(parts)
    s.add(f'<line x1="{x + 20}" y1="{y + 222}" x2="{x + w - 20}" y2="{y + 222}" stroke="{s.col("border")}" stroke-width="1"/>')
    s.text(x + 20, y + 246, text, "m400", 15, "muted")
    return s


# ---------------------------------------------------------------- video tiles
def video(t, v):
    s = Svg(292, 296, t, f"{v['title']}, {long_date(v['date'])}")
    s.board(stroke=False)
    x, y, w, h = 14, 14, 264, 268
    s.card(x, y, w, h, "card", 12)
    s.image(x + 12, y + 12, w - 24, 135, v["thumb"], 8)
    px, py = x + w - 36, y + 122
    s.add(f'<circle cx="{px}" cy="{py}" r="16" fill="{s.col("pop")}" stroke="{s.col("border")}" stroke-width="1.5"/>'
          f'<path d="M{px - 4} {py - 8} L{px + 8} {py} L{px - 4} {py + 8} Z" fill="{s.col("on-pop")}"/>')
    lines = wrap(v["title"], "f600", 18, w - 24)
    if len(lines) > 2:
        lines = lines[:2]
        while text_width(lines[1] + "...", "f600", 18) > w - 24:
            lines[1] = lines[1].rsplit(" ", 1)[0]
        lines[1] += "..."
    ly = y + 176
    for line in lines:
        s.text(x + 12, ly, line, "f600", 18)
        ly += 23
    s.text(x + 12, y + h - 16, f"{long_date(v['date'])}  ·  YouTube", "m400", 15, "muted")
    return s
