#!/usr/bin/env python3
"""Builds the SVG cards used by the profile README. Standard library only."""
import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USER = os.environ.get("PROFILE_USER", "Robochampion5")
OUT = Path(__file__).resolve().parent.parent / "assets"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

# ---- Edit these -------------------------------------------------------------
NAME = "Adarsh Singh"
TAGLINE = "Integrated M.Tech Student at IIIT Bangalore."
# Used for the project cards. Order here = order on the profile.
PROJECTS = {
    "Nyaya_Setu": ["ADR suitability screening for", "India's district courts."],
    "Shared_Scoop_Mobile_App": ["Community pools that unlock wholesale", "prices on supplements."],
    "Whisper_Slate": ["Students whisper doubts; the teacher", "sees what to re-teach. Team project."],
    "Vanilla-Fluid-Solver": ["Real-time 2D fluid simulation", "running on the GPU."],
}
# -----------------------------------------------------------------------------

BG, CARD, LINE = "#0d1117", "#161b22", "#262d36"
FG, MUTED, GREEN = "#f0f6fc", "#8b949e", "#3fb950"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

# 5x7 pixel font, one string of 35 bits per glyph
FONT = {k: v.replace(" ", "") for k, v in {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01110", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    ">": "10000 01000 00100 00010 00100 01000 10000", " ": "00000 00000 00000 00000 00000 00000 00000",
}.items()}


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def ptext(text, x, y, px, fill):
    out = []
    for i, ch in enumerate(text.upper()):
        for n, bit in enumerate(FONT.get(ch, FONT[" "])):
            if bit == "1":
                out.append(f"M{x + i * 6 * px + n % 5 * px} {y + n // 5 * px}h{px}v{px}h-{px}z")
    return f'<path fill="{fill}" d="{"".join(out)}"/>'


def pwidth(text, px):
    return (len(text) * 6 - 1) * px


def text(s, x, y, size=14, fill=FG, font=SANS, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'


def card(x, y, w, h):
    return rect(x, y, w, h, CARD, f'rx="12" stroke="{LINE}"')


def save(name, w, h, body, label):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{escape(label)}">{body}</svg>', encoding="utf-8")


def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "profile-readme", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def fetch_github(token):
    query = """query($login:String!){ user(login:$login){
      location followers{totalCount}
      repositories(first:100, ownerAffiliations:OWNER, privacy:PUBLIC, orderBy:{field:PUSHED_AT,direction:DESC}){
        totalCount nodes{ name isFork stargazerCount
          defaultBranchRef{ target{ ... on Commit{ history(first:5){ nodes{ messageHeadline committedDate author{user{login}} } } } } } } }
      contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } } }"""
    res = json.loads(get("https://api.github.com/graphql",
                         json.dumps({"query": query, "variables": {"login": USER}}).encode(),
                         {"Authorization": f"Bearer {token}"}))
    if res.get("errors"):
        sys.exit(f"GitHub API error: {res['errors']}")
    u = res["data"]["user"]
    repos = u["repositories"]["nodes"]
    commits = []
    for r in repos:
        if r["name"].lower() == USER.lower() or r["isFork"] or not r["defaultBranchRef"]:
            continue  # skip the profile repo so the bot's own commits never show up
        for c in r["defaultBranchRef"]["target"]["history"]["nodes"]:
            if ((c["author"] or {}).get("user") or {}).get("login", "").lower() == USER.lower():
                commits.append((c["committedDate"], r["name"], c["messageHeadline"]))
    commits.sort(reverse=True)
    cc = u["contributionsCollection"]
    return {
        "location": u["location"] or "Bangalore",
        "followers": u["followers"]["totalCount"], 
        "repos": u["repositories"]["totalCount"], "stars": sum(r["stargazerCount"] for r in repos),
        "repo_stars": {r["name"]: r["stargazerCount"] for r in repos},
        "year": cc["contributionCalendar"]["totalContributions"],
        "weeks": [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]]
                  for w in cc["contributionCalendar"]["weeks"]],
        "log": [f"{r}: {m}" for _, r, m in commits[:8]],
        "active": commits[0][1] if commits else next(iter(PROJECTS)),
    }


def streaks(weeks, today):
    best = run = 0
    days = [(d, c) for w in weeks for d, c in w if d <= today]
    for _, c in days:
        run = run + 1 if c else 0
        best = max(best, run)
    current = 0
    # an empty "today" does not break the streak yet
    for _, c in reversed(days[:-1] if days and not days[-1][1] else days):
        if not c:
            break
        current += 1
    return current, best


def monthly(weeks, today):
    """Contribution totals for the last 12 calendar months, oldest first."""
    totals = {}
    for w in weeks:
        for date, c in w:
            totals[date[:7]] = totals.get(date[:7], 0) + c
    y, m = today.year, today.month
    keys = [f"{(y * 12 + m - 1 - i) // 12}-{(y * 12 + m - 1 - i) % 12 + 1:02d}" for i in range(11, -1, -1)]
    return [(k, totals.get(k, 0)) for k in keys]


def window(d, today):
    """A night city: one tower per month, height set by that month's contributions."""
    s = [rect(40, 56, 250, 200, "#10141c"), rect(50, 66, 230, 180, "#101a33")]
    for i, (x, y) in enumerate([(62, 80), (98, 104), (130, 76), (176, 96), (212, 74), (250, 110), (74, 126)]):
        s.append(f'<rect x="{x}" y="{y}" width="3" height="3" fill="#fff"><animate attributeName="opacity" '
                 f'values="1;.2;1" dur="{2 + i % 3}s" repeatCount="indefinite"/></rect>')
    s.append(rect(244, 78, 22, 22, "#e8e6d9") + rect(238, 74, 18, 18, "#101a33"))
    months = monthly(d["weeks"], today)
    top = max([c for _, c in months] + [1])
    for i, (_, c) in enumerate(months):
        x, h = 53 + i * 19, 8 + round(120 * c / top)
        s.append(rect(x, 246 - h, 16, h, "#2c3a5e" if i % 2 else "#34456e"))
        for n, y in enumerate(range(246 - h + 5, 240, 11)):
            for k, dx in enumerate((3, 10)):
                if (i + n + k) % 3:
                    s.append(f'<rect x="{x + dx}" y="{y}" width="3" height="5" fill="#ffd866"><animate '
                             f'attributeName="opacity" values="1;1;.15;1" dur="{4 + (i * 3 + n + k) % 5}s" '
                             'repeatCount="indefinite"/></rect>')
    s += [rect(30, 256, 270, 16, "#6b4a30"), ptext("LAST 12 MONTHS", 200 - pwidth("LAST 12 MONTHS", 2) // 2, 280, 2, MUTED)]
    return "".join(s)


def hero(d, now):
    W, H = 1000, 500
    s = ['<defs><clipPath id="c"><rect width="1000" height="500" rx="14"/></clipPath>'
         '<clipPath id="m"><rect x="360" y="132" width="280" height="150"/></clipPath></defs><g clip-path="url(#c)">',
         rect(0, 0, W, H, "#1b2030")]
    s += [rect(x, 0, 36, 394, "#1f2536") for x in range(0, W, 72)]
    s.append(window(d, now.date()))
    nw = pwidth(NAME, 5) + 34
    s += [rect(500 - nw // 2, 40, nw, 68, "#10141c"), rect(505 - nw // 2, 45, nw - 10, 58, "#f4e9d3"),
          ptext(NAME, 500 - pwidth(NAME, 5) // 2, 57, 5, "#2b211c")]
    # clock showing the time of the last refresh
    s.append('<circle cx="918" cy="80" r="34" fill="#f4e9d3" stroke="#10141c" stroke-width="6"/>')
    for ang, length, wd in [((now.hour % 12) * 30 + now.minute / 2, 17, 5), (now.minute * 6, 25, 3)]:
        s.append(f'<line x1="918" y1="80" x2="918" y2="{80 - length}" stroke="#2b211c" stroke-width="{wd}" '
                 f'transform="rotate({ang} 918 80)"/>')
    # shelf: one book per public repository
    colours = ["#3178c6", "#f1e05a", "#3fb950", "#f34b7d", "#e34c26", "#a371f7", "#39c5cf"]
    for i in range(min(d["repos"], 18)):
        x, y = 806 + (i % 9) * 18, (196 if i < 9 else 282) - (i * 7) % 16
        base = 214 if i < 9 else 300
        s += [rect(x, y - 20, 15, base - y + 20, colours[i % 7]), rect(x, y - 10, 15, 4, "#00000044")]
    s += [rect(796, 214, 184, 14, "#6b4a30"), rect(796, 300, 184, 14, "#6b4a30")]
    # monitor with a scrolling git log
    s += [rect(348, 120, 304, 174, "#444b59"), rect(360, 132, 280, 150, "#0f1c36"), rect(470, 294, 60, 20, "#39404d")]
    lines = ["$ git log --oneline"] + ([l[:34] for l in d["log"]] or ["nothing yet"])
    LH = 19
    rows = "".join(text(l, 368, 150 + i * LH, 12, "#c9d1d9" if l.startswith("$") else "#7ee787", MONO,
                        'xml:space="preserve"') for i, l in enumerate(lines * 2))
    shift = len(lines) * LH
    s.append(f'<g clip-path="url(#m)"><g>{rows}<animateTransform attributeName="transform" type="translate" '
             f'from="0 0" to="0 -{shift}" dur="{len(lines) * 2}s" repeatCount="indefinite"/></g></g>')
    # lamp, desk, mug with steam, chair, plant
    s += ['<path d="M290 190h55l45 124h-145z" fill="#ffe9a8" opacity=".10"/>', rect(290, 170, 58, 22, "#f2cc60"),
          rect(314, 192, 8, 120, "#4a505c"),
          rect(250, 312, 500, 24, "#6b4a30"), rect(270, 336, 16, 84, "#57381f"), rect(714, 336, 16, 84, "#57381f"),
          rect(676, 280, 32, 32, "#e6e0d2"), rect(708, 288, 10, 14, "#e6e0d2")]
    for i, x in enumerate([682, 694]):
        s.append(f'<rect x="{x}" y="270" width="5" height="9" fill="#cfd6e0"><animate attributeName="y" values="272;250" '
                 f'dur="2s" begin="{i * .7}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" '
                 f'dur="2s" begin="{i * .7}s" repeatCount="indefinite"/></rect>')
    s += [rect(0, 420, W, 80, "#3a2a24"), rect(0, 420, W, 9, "#5a3b2a")]
    s += [rect(x + (y % 52), y, 190, 4, "#2f211c") for y in (452, 482) for x in range(-40, 1000, 200)]
    s += [rect(560, 330, 110, 12, "#2f3642"), rect(608, 342, 14, 84, "#2f3642"), rect(575, 420, 80, 8, "#2f3642")]
    s.append('<g transform="translate(-85 0)">')
    s += [rect(120, 366, 66, 56, "#9a5b3c"), rect(114, 360, 78, 12, "#7d4830"), rect(148, 284, 10, 76, "#2ea043"),
          rect(112, 322, 40, 14, "#2ea043"), rect(156, 298, 40, 14, "#2ea043"), rect(156, 336, 32, 12, "#2ea043")]
    s.append("</g>")
    # cat with a swishing tail and a blink
    s += [rect(842, 394, 80, 30, "#e8a75d"), rect(902, 372, 36, 32, "#e8a75d"), rect(902, 362, 10, 10, "#c9823d"),
          rect(928, 362, 10, 10, "#c9823d"), rect(852, 402, 50, 6, "#c9823d")]
    for x in (910, 925):
        s.append(f'<rect x="{x}" y="383" width="5" height="6" fill="#2b211c"><animate attributeName="height" '
                 'values="6;6;1;6" keyTimes="0;.92;.95;1" dur="4s" repeatCount="indefinite"/></rect>')
    s.append('<g><path d="M846 406h-34v-9h-9v-14h9v9h9v5h25z" fill="#c9823d"/><animateTransform attributeName="transform" '
             'type="rotate" values="0 846 402;12 846 402;0 846 402" dur="2.4s" repeatCount="indefinite"/></g>')
    stamp = f"UPDATED {now:%d %b %H %M} IST"
    s.append(ptext(stamp, 984 - pwidth(stamp, 2), 478, 2, "#a89488"))
    s.append("</g>")
    save("room.svg", W, H, "".join(s), f"{NAME}: pixel-art desk with a contribution skyline and recent commits")


def robot(d, today):
    """The player card: level grows with contributions, mood follows recent activity."""
    active = [date for w in d["weeks"] for date, c in w if c and date <= today.isoformat()]
    idle = (today - dt.date.fromisoformat(max(active))).days if active else 999
    level, xp = d["year"] // 25 + 1, d["year"] % 25
    awake = idle <= 3
    x0, y0 = 760, 18
    s = [rect(x0, y0, 200, 214, "#0f1c36", f'rx="10" stroke="{GREEN}" stroke-width="2"')]
    bot = [rect(838, 40, 44, 6, "#8b949e"), rect(857, 46, 6, 14, "#8b949e"),
           f'<rect x="854" y="32" width="12" height="10" fill="{GREEN if awake else "#f2cc60"}"><animate '
           'attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></rect>',
           rect(818, 60, 84, 56, "#c9d1d9"), rect(808, 76, 10, 22, "#8b949e"), rect(902, 76, 10, 22, "#8b949e"),
           rect(826, 68, 68, 40, "#161b22")]
    for x in (836, 870):
        if awake:
            bot.append(f'<rect x="{x}" y="78" width="14" height="14" fill="#39d353"><animate attributeName="height" '
                       'values="14;14;2;14" keyTimes="0;.9;.95;1" dur="3.5s" repeatCount="indefinite"/></rect>')
        else:
            bot.append(rect(x, 86, 14, 4, "#39d353"))
    bot += [rect(848, 98, 24, 4, "#39d353"), rect(852, 116, 16, 6, "#8b949e"), rect(830, 122, 60, 36, "#3b82c4"),
            rect(816, 126, 12, 28, "#8b949e"), rect(892, 126, 12, 28, "#8b949e"), rect(850, 132, 20, 14, "#f2cc60"),
            rect(838, 158, 14, 12, "#8b949e"), rect(868, 158, 14, 12, "#8b949e")]
    s.append('<g>' + "".join(bot) + '<animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" '
             f'dur="{1.4 if awake else 4}s" repeatCount="indefinite"/></g>')
    if not awake:
        for i, (x, y) in enumerate([(918, 66), (930, 48), (942, 30)]):
            s.append('<g opacity="0">' + ptext("Z", x, y, 2, FG) + '<animate attributeName="opacity" values="0;1;0" '
                     f'dur="2.4s" begin="{i * .6}s" repeatCount="indefinite"/></g>')
    mood = "CODING" if awake else "RECHARGING"
    s.append(ptext(mood, 860 - pwidth(mood, 2) // 2, 176, 2, GREEN if awake else "#f2cc60"))
    lv = f"LEVEL {level}"
    s.append(ptext(lv, 860 - pwidth(lv, 2) // 2, 196, 2, FG))
    s += [rect(776 + i * 17, 216, 14, 8, GREEN if i < xp * 10 // 25 else LINE) for i in range(10)]
    return "".join(s)


def about(d, today):
    s = [card(1, 1, 998, 248), ptext("> ABOUT", 40, 38, 3, GREEN), text(NAME, 40, 108, 34, extra='font-weight="700"'),
         text(TAGLINE, 40, 146, 18, "#c9d1d9"),
         text(f"Latest work: {d['active']}.", 40, 174, 18, "#c9d1d9"),
         text(f"{d['location']} · {d['repos']} public repositories · ★ {d['stars']} stars", 40, 210, 14, MUTED, MONO),
         robot(d, today)]
    save("about.svg", 1000, 250, "".join(s), f"About {NAME}. {TAGLINE}")


def stats(d, best):
    days = sum(1 for w in d["weeks"] for _, c in w if c)
    items = [(d["year"], "CONTRIBUTIONS"), (days, "ACTIVE DAYS"), (d["stars"], "STARS"), (best, "BEST STREAK")]
    s = [card(1, 1, 998, 108)]
    for i, (v, label) in enumerate(items):
        x = 40 + i * 250
        s += [ptext(str(v), x, 22, 6, FG), ptext(label, x, 76, 3, MUTED)]
    save("stats.svg", 1000, 110, "".join(s), ", ".join(f"{v} {l.lower()}" for v, l in items))


def identicon(name, x, y, colour):
    seed, s = 2166136261, [rect(x, y, 112, 112, colour, 'rx="10" opacity=".25"')]
    for ch in name:
        seed = ((seed ^ ord(ch)) * 16777619) % 2**32
    for j in range(9):
        for i in range(5):
            seed = (seed * 1103515245 + 12345) % 2**31
            if (seed >> 16) % 2:
                s += [rect(x + 11 + c * 10, y + 11 + j * 10, 10, 10, colour) for c in {i, 8 - i}]
    return "".join(s)


def projects(d):
    save("projects-title.svg", 1000, 50, ptext("> PROJECTS", 4, 11, 4, GREEN)
         + f'<line x1="256" y1="25" x2="1000" y2="25" stroke="{LINE}" stroke-width="2" stroke-dasharray="8 8"/>', "Projects")
    colours = ["#3b82c4", "#3178c6", "#f2e05a", "#a371f7"]
    for i, (name, desc) in enumerate(PROJECTS.items()):
        size = 20 if len(name) < 22 else 18
        s = [card(1, 1, 494, 188), identicon(name, 18, 38, colours[i % 4]),
             text(name, 150, 55, size, font=MONO, extra='font-weight="700"')]
        s += [text(line, 150, 88 + n * 22, 15, MUTED) for n, line in enumerate(desc)]
        s.append(text(f"★ {d['repo_stars'].get(name, 0)}", 150, 160, 18, GREEN, MONO, 'font-weight="700"'))
        save(f"project-{i + 1}.svg", 496, 190, "".join(s), f"{name}: {' '.join(desc)}")


def activity(d, current, best):
    weeks = d["weeks"][-53:]
    days = [(date, c) for w in weeks for date, c in w]
    top = max([c for _, c in days] + [1])
    busy = max(days, key=lambda x: x[1])
    last = max([date for date, c in days if c], default=None)
    nice = lambda iso: f"{dt.date.fromisoformat(iso):%d %b}" if iso else "none"
    shades = ["#1d232c", "#0e4429", "#006d32", "#26a641", "#39d353"]
    s = [card(1, 1, 998, 228), ptext("> ACTIVITY", 40, 34, 3, GREEN)]
    for i, w in enumerate(weeks):
        for date, c in w:
            row = (dt.date.fromisoformat(date).weekday() + 1) % 7
            level = 0 if not c else min(4, 1 + int(3 * c / top + .5))
            s.append(rect(40 + i * 13, 90 + row * 13, 11, 11, shades[level], 'rx="2"'))
        month = [date for date, _ in w if date.endswith("-01")]
        if month and i < 51:
            s.append(text(f"{dt.date.fromisoformat(month[0]):%b}", 40 + i * 13, 82, 10, MUTED, MONO))
    for i, (label, v) in enumerate([("CURRENT STREAK", f"{current} days"),
                                    ("BUSIEST DAY", f"{busy[1]} on {nice(busy[0])}" if busy[1] else "none"),
                                    ("LAST ACTIVE", nice(last))]):
        y = 48 + i * 55
        s += [text(label, 772, y + 6, 12, MUTED, MONO, 'letter-spacing="2"'),
              text(v, 772, y + 34, 24, extra='font-weight="700"')]
    save("activity.svg", 1000, 230, "".join(s), f"{d['year']} contributions in the last year, best streak {best} days")


def render(d, now):
    current, best = streaks(d["weeks"], now.date().isoformat())
    hero(d, now)
    about(d, now.date())
    stats(d, best)
    projects(d)
    activity(d, current, best)


if __name__ == "__main__":
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GITHUB_TOKEN")
    render(fetch_github(token), dt.datetime.now(IST))
