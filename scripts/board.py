# The "On GitHub" stats board in the Addis Obsidian & Gold precision-engineering theme.
# Desktop is 880 wide; the phone variant is 440 wide with a 2-column grid.
from cards import fmt, long_date, short_date
from svgkit import Svg, wrap

FILLS = ["pop", "go", "lx", "rd", "li", "pop", "go"]
ROT = [0, 0, 0, 0, 0, 0, 0]


def streak_text(cur):
    if cur["days"] <= 0 or not cur["start"]:
        return "no streak right now"
    return f"current streak, since {short_date(cur['start'])}"


def counters(data):
    c, r = data["contrib"], data["repos"]
    cur, best = c["current_streak"], c["longest_streak"]
    since = f"contributions since {c['since_year']}"
    return [
        (fmt(c["last_year"]), "contributions in the last year"),
        (f"{cur['days']} days", streak_text(cur)),
        (f"{best['days']} days", "longest streak ever"),
        (fmt(c["all_time"]), since),
        (fmt(r["public_repos"]), "public repos"),
        (fmt(r["stars"]), "stars earned"),
        (fmt(r["downloads"]), "release downloads"),
    ]


def board_label(data):
    c, r = data["contrib"], data["repos"]
    cur, best = c["current_streak"], c["longest_streak"]
    streak = (f"a {cur['days']}-day current streak, since {short_date(cur['start'])}" if cur["days"] > 0 and cur["start"]
              else "no streak right now")
    return (f"On GitHub: {fmt(c['last_year'])} contributions in the last year, {streak}, "
            f"longest streak {best['days']} days, {fmt(c['all_time'])} contributions since {c['since_year']}, "
            f"{r['public_repos']} public repos, {r['stars']} stars earned, {fmt(r['downloads'])} downloads of my releases.")


def sticker(s, x, y, w, h, fill, rot=0):
    """Precision KPI panel with crisp border and top accent strip."""
    s.rect(x, y, w, h, "card", 12, "border", 1.5)
    s.rect(x + 1, y + 1, w - 2, 4, fill, 3)


ICONS = {
    "calendar": [("M5 5H19A2 2 0 0 1 21 7V19A2 2 0 0 1 19 21H5A2 2 0 0 1 3 19V7A2 2 0 0 1 5 5Z", False),
                 ("M3 10H21", False), ("M8 3V7", False), ("M16 3V7", False)],
    "flame": [("M12 2.5C12.5 7 18 9 18 14.5A6 6 0 0 1 6 14.5C6 11.5 8 10 9 8C10 10 11 10.5 12 9.5C12.5 7 12 4.5 12 2.5Z", True)],
    "trophy": [("M7 4H17V10A5 5 0 0 1 7 10Z", False), ("M7 6H4V8A3 3 0 0 0 7 11", False),
               ("M17 6H20V8A3 3 0 0 1 17 11", False), ("M12 15V19", False), ("M8 20.5H16", False)],
    "chart": [("M4 20V12H8V20Z", True), ("M10 20V5H14V20Z", True), ("M16 20V9H20V20Z", True)],
    "folder": [("M3 7A2 2 0 0 1 5 5H9L11 7.5H19A2 2 0 0 1 21 9.5V18A2 2 0 0 1 19 20H5A2 2 0 0 1 3 18Z", False)],
    "star": [("M12 3L14.7 8.6L20.8 9.5L16.4 13.8L17.4 19.9L12 17L6.6 19.9L7.6 13.8L3.2 9.5L9.3 8.6Z", True)],
    "download": [("M10 3H14V9H18L12 16L6 9H10Z", True), ("M4 18.5H20V21H4Z", True)],
}
ICON_OF = ["calendar", "flame", "trophy", "chart", "folder", "star", "download"]


def icon(s, kind, x, y, size, fill="pop"):
    k = size / 24
    parts = "".join(f'<path d="{d}" fill="{s.col(fill) if closed else "none"}"/>' for d, closed in ICONS[kind])
    s.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f})" stroke="{s.col("text")}" stroke-width="{1.8 / k:.2f}" '
          f'stroke-linecap="round" stroke-linejoin="round">{parts}</g>')


def github_board(t, data):
    cs = counters(data)
    W = 880
    s = Svg(W, 330, t, board_label(data))
    s.board()
    s.rect(28, 28, 5, 26, "pop", 2.5)
    s.text(42, 50, "On GitHub", "f700", 28)
    s.text(852, 48, f"updated nightly · {long_date(data['today'])}", "m400", 15, "muted", "end")
    for i in range(4):
        x, y = 28 + i * 210, 74
        sticker(s, x, y, 194, 138, FILLS[i])
        icon(s, ICON_OF[i], x + 194 - 16 - 26, y + 16, 26, "pop" if i in (0, 1) else "go")
        num, lab = cs[i]
        s.text(x + 16, y + 68, num, "f700", 36)
        ly = y + 94
        for line in wrap(lab, "m400", 15, 162)[:3]:
            s.text(x + 16, ly, line, "m400", 15, "muted")
            ly += 19
    for j in range(3):
        x, y = (28, 294, 560)[j], 232
        w = (246, 246, 292)[j]
        s.rect(x, y, w, 66, "card", 12, "border", 1.5)
        icon(s, ICON_OF[4 + j], x + 16, y + 18, 28, "pop" if j == 1 else "go")
        num, lab = cs[4 + j]
        nw = s.text(x + 56, y + 43, num, "f700", 30)
        s.text(x + 56 + nw + 10, y + 39, lab, "m400", 15, "muted")
    return s
