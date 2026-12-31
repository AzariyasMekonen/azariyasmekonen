# Phone variants in the Addis Obsidian & Gold precision-engineering theme (440px wide).
from board import FILLS, ICON_OF, counters, icon, board_label, sticker
from cards import (BANNER_2027_ALT, TAGS, app_label, app_fact, draw_2027_badge,
                   draw_new_year_heading, draw_sparkle, fit_size, hero_label, long_date, name_line,
                   status_pill_tag, terminal_height, whoami_label, whoami_lines, _terminal)
from svgkit import Svg, text_width, wrap


def banner_2027_phone(t):
    """Draw the mobile Happy New Year 2027 architectural banner."""
    s = Svg(440, 162, t, BANNER_2027_ALT)
    s.board()
    draw_2027_badge(s, 24, 22, 110, 50, 30, radius=10)
    draw_sparkle(s, 168, 46, 10, "pop")
    draw_sparkle(s, 206, 36, 7.5, "go")
    draw_sparkle(s, 240, 52, 6, "muted")
    status_pill_tag(s, 274, 32, "fresh start", "li", "text", live=True)
    draw_new_year_heading(s, 24, 108, 32)
    s.text(24, 138, "Shipping bold ideas & clean systems in 2027", "f500", 16, "muted")
    return s


def hero_phone(t, data, P):
    tag_lines = wrap(P["tagline"]["value"], "f500", 18, 392)
    chip_y0 = 132 + 25 * len(tag_lines)
    places, cx, cy = [], 24, chip_y0
    for lab, fill in TAGS:
        w = text_width(lab, "f600", 15) + 24
        if cx + w > 416:
            cx, cy = 24, cy + 40
        places.append((cx, cy, lab, fill))
        cx += w + 10
    name = P.get("name", "Azariyas")
    s = Svg(440, int(cy + 30 + 26), t, hero_label(P, data))
    s.board()
    s.zlogo(24, 24, 72)
    name_line(s, 112, 74, 38, name)
    dom = P.get("domain", "github.com")
    dw = text_width(dom, "m500", 15) + 34
    status_pill_tag(s, 440 - 24 - dw, 20, dom, "card", "text", live=True)
    ly = 128
    for line in tag_lines:
        s.text(24, ly, line, "f500", 18, "muted")
        ly += 25
    for px, py, lab, fill in places:
        s.chip(px, py, lab, fill, "f600", 15, 30, 12, 1.5, 8, 0)
    return s


def whoami_phone(t, data, P):
    L, _ = whoami_lines(data, P, phone=True)
    L += [[("$ ", "pop", "m500")]]
    h = terminal_height(L, 16, 26, 408, 18)
    s = Svg(440, h + 36, t, whoami_label(data, P))
    s.board()
    term_title = f"{P.get('name', 'azariyas').lower()}@addis-ababa: ~"
    _terminal(s, 16, 18, 408, h, term_title, L, 16, 26, 18)
    return s


def github_board_phone(t, data):
    cs = counters(data)
    s = Svg(440, 534, t, board_label(data))
    s.board()
    s.rect(24, 26, 5, 24, "pop", 2.5)
    s.text(38, 47, "On GitHub", "f700", 26)
    s.text(416, 46, "updated nightly", "m400", 15, "muted", "end")
    sticker(s, 24, 72, 392, 100, FILLS[0])
    s.text(42, 124, cs[0][0], "f700", 46)
    nw = text_width(cs[0][0], "f700", 46)
    icon(s, ICON_OF[0], 24 + 392 - 16 - 30, 72 + 14, 30, "pop")
    for k, line in enumerate(wrap(cs[0][1], "m400", 15, 392 - 42 - nw - 16 - 36)[:3]):
        s.text(42 + nw + 14, 114 + k * 19, line, "m400", 15, "muted")
    y = 190
    for k in range(1, 7):
        col, row = (k - 1) % 2, (k - 1) // 2
        x, yy = 24 + col * 202, y + row * 108
        sticker(s, x, yy, 190, 94, FILLS[k])
        icon(s, ICON_OF[k], x + 190 - 14 - 22, yy + 12, 22, "pop" if k in (1, 5) else "go")
        s.text(x + 14, yy + 44, cs[k][0], "f700", 30)
        for m, line in enumerate(wrap(cs[k][1], "m400", 15, 190 - 28)[:2]):
            s.text(x + 14, yy + 66 + m * 18, line, "m400", 15, "muted")
    return s


# ---------------------------------------------------------------- app cards, video tiles, labels
def app_phone(t, a, data, P):
    s = Svg(440, 236, t, app_label(a, app_fact(a, data, P)))
    s.board(stroke=False)
    x, y, w, h = 14, 14, 412, 208
    s.card(x, y, w, h, "card", 12, shadow=0, sw=1.5)
    s.rect(x + 1, y + 1, w - 2, 5, a["tint"], 4)
    row_y, row_h, ic = y + 24, 96, 76
    s.project_icon(a["id"], x + 20, row_y + (row_h - ic) / 2, ic)
    nx, avail = x + 20 + ic + 18, w - 20 - ic - 18 - 16
    size = 44
    while size > 26 and max(text_width(l, "f700", size) for l in wrap(a["name"], "f700", size, avail)) > avail:
        size -= 1
    lines = wrap(a["name"], "f700", size, avail)
    lh = size + 4
    base = row_y + (row_h - len(lines) * lh) / 2 + size * 0.82
    for k, line in enumerate(lines):
        s.text(nx, base + k * lh, line, "f700", size)
    status = a.get("status_phone", a["status"])
    psize = fit_size(status, "m500", 30, w - 44 - 28, 24)
    scol = "go" if status in ("active", "open source") else "pop"
    s.add(f'<circle cx="{x + 30}" cy="{row_y + row_h + 32}" r="7" fill="{s.col(scol)}"/>')
    s.text(x + 48, row_y + row_h + 41, status, "m500", psize, "go-ink" if scol == "go" else "muted")
    return s


def video_phone(t, v):
    size, maxw = 32, 264 - 24
    lines = wrap(v["title"], "f600", size, maxw)
    if len(lines) > 2:
        lines = lines[:2]
        while lines[1] and text_width(lines[1] + "...", "f600", size) > maxw:
            lines[1] = lines[1].rsplit(" ", 1)[0] if " " in lines[1] else lines[1][:-1]
        lines[1] += "..."
    for k, line in enumerate(lines):
        while text_width(line, "f600", size) > maxw:
            line = line[:-4] + "..."
        lines[k] = line
    s = Svg(292, 280, t, f"{v['title']}, {long_date(v['date'])}")
    s.board(stroke=False)
    x, y, w, h = 14, 14, 264, 252
    s.card(x, y, w, h, "card", 12)
    s.image(x + 12, y + 12, w - 24, 135, v["thumb"], 8)
    px, py = x + w - 36, y + 122
    s.add(f'<circle cx="{px}" cy="{py}" r="16" fill="{s.col("pop")}" stroke="{s.col("border")}" stroke-width="1.5"/>'
          f'<path d="M{px - 4} {py - 8} L{px + 8} {py} L{px - 4} {py + 8} Z" fill="{s.col("on-pop")}"/>')
    for k, line in enumerate(lines):
        s.text(x + 12, y + 147 + 14 + 26 + k * 38, line, "f600", size)
    return s


def label_phone(t, title, fill):
    s = Svg(440, 68, t, title)
    s.rect(16, 16, 6, 36, "pop", 3)
    s.text(34, 46, title, "f700", 34)
    return s
