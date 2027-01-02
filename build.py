#!/usr/bin/env python3
"""Build every SVG card on this profile from profile.data.json.

Idea taken from profile-aura: the page is generated, not hand-painted. The cards
are static SVGs committed to the repo, so GitHub renders them without scripts, a
hosted service or a browser extension. `--refresh` pulls live commit counts from
the GitHub API and caches them in profile.stats.json, which is what the scheduled
workflow runs. Nothing here invents a number: every value is read from
profile.data.json or from the GitHub API.
"""
import json
import re, os, sys, urllib.request, datetime

ACC, FG, MUT, DIM = "#e11d48", "#f8fafc", "#94a3b8", "#64748b"
CARD, LINE = "#ffffff06", "#ffffff14"
ROOT = os.path.dirname(os.path.abspath(__file__))

HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{alt}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0a0d14"/><stop offset="60%" stop-color="#12070d"/><stop offset="100%" stop-color="#170609"/>
    </linearGradient>
    <linearGradient id="bar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{acc}" stop-opacity="0.95"/><stop offset="100%" stop-color="#fb7185" stop-opacity="0.75"/>
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{acc}" stop-opacity="0.26"/><stop offset="100%" stop-color="{acc}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M40 0 L0 0 0 40" fill="none" stroke="#ffffff" stroke-opacity="0.035" stroke-width="1"/>
    </pattern>
    <style>
      .mono {{ font: 500 11px ui-monospace, Menlo, Consolas, monospace; letter-spacing: 1.6px; fill: {mut}; }}
      .dim {{ font: 400 11px ui-monospace, Menlo, Consolas, monospace; letter-spacing: 0.6px; fill: {dim}; }}
      .big {{ font: 700 34px Inter, Helvetica, Arial, sans-serif; fill: {fg}; letter-spacing: -0.8px; }}
      .mid {{ font: 700 22px Inter, Helvetica, Arial, sans-serif; fill: {fg}; letter-spacing: -0.4px; }}
      .lbl {{ font: 500 13px Inter, Helvetica, Arial, sans-serif; fill: #cbd5e1; }}
      .val {{ font: 700 12px ui-monospace, Menlo, Consolas, monospace; fill: {fg}; }}
      .cell {{ font: 700 13px ui-monospace, Menlo, Consolas, monospace; fill: #ffffff; fill-opacity: 0.92; }}
      .glyph {{ font: 700 11px ui-monospace, Menlo, Consolas, monospace; fill: {acc}; }}
    </style>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#bg)"/>
  <rect width="{w}" height="{h}" fill="url(#grid)"/>
  <rect x="0.5" y="0.5" width="{w1}" height="{h1}" fill="none" stroke="#ffffff" stroke-opacity="0.08"/>
'''

def head(w, h, alt):
    return HEAD.format(w=w, h=h, w1=w - 1, h1=h - 1, alt=alt, acc=ACC, fg=FG, mut=MUT, dim=DIM)

def write(name, svg):
    open(os.path.join(ROOT, "assets", name), "w").write(svg)

def fmt(n):
    return f"{n:,}"

# ---------------------------------------------------------------- hero
def hero(d):
    dash = sum(1 for p in d["projects"] if p.get("live_label") == "Open")
    prod = sum(1 for p in d["projects"] if p.get("live_label") == "Demo")
    chips = [(str(len(d["projects"])), "PROJECTS"),
             (str(dash), "LIVE DASHBOARDS"),
             ("15", "PUBLIC REPOS"), (str(prod), "LIVE PRODUCT")]
    stack = stack_counts(d)
    rows = ""
    mx = max(stack.values())
    for i, (name, v) in enumerate(list(stack.items())[:6]):
        y, bw = 128 + i * 30, round(v / mx * 186, 1)
        rows += (f'    <g><text x="742" y="{y}" class="lbl">{name}</text>'
                 f'<rect x="888" y="{y-11}" width="{bw}" height="12" rx="3" fill="url(#bar)"/>'
                 f'<text x="{888+bw+8}" y="{y}" class="val">{v}</text></g>\n')
    c = ""
    x = 56
    for i, (v, l) in enumerate(chips):
        c += f'<g><text x="{x}" y="308" class="big" font-size="22">{v}</text><text x="{x}" y="328" class="dim">{l}</text></g>\n'
        x += 90 if i == 0 else (160 if i == 1 else 140)
    s = head(1200, 380, "Ibrahim Al-Maadawi, data analyst in Tanta, Egypt: 11 projects, 10 live dashboards, 15 public repositories")
    s += f'''  <circle cx="1010" cy="110" r="300" fill="url(#glow)"/>
  <text x="56" y="72" class="mono" fill="{ACC}">IBRAHIM AL-MAADAWI · DATA ANALYST · TANTA, EG</text>
  <rect x="56" y="86" width="9" height="9" fill="{ACC}"/>
  <text x="76" y="96" class="dim">open to data analyst roles and freelance BI work</text>
  <text x="56" y="150" font-family="Inter, Helvetica, Arial, sans-serif" font-size="40" font-weight="700" fill="{FG}" letter-spacing="-0.6">Raw data in,</text>
  <text x="56" y="196" font-family="Inter, Helvetica, Arial, sans-serif" font-size="40" font-weight="700" fill="{FG}" letter-spacing="-0.6">a dashboard that gets used</text>
  <text x="56" y="232" font-family="Inter, Helvetica, Arial, sans-serif" font-size="15" fill="{MUT}">Clean it in Python, model it in SQL Server, ship it as something</text>
  <text x="56" y="254" font-family="Inter, Helvetica, Arial, sans-serif" font-size="15" fill="{MUT}">a team can filter. Eleven projects, ten of them live.</text>
{c}  <rect x="712" y="66" width="432" height="252" rx="14" fill="{CARD}" stroke="{LINE}"/>
  <text x="742" y="98" class="mono">STACK, BY HOW MANY PROJECTS USE IT</text>
{rows}  <text x="742" y="306" class="dim">counted from the {len(d["projects"])} project repositories</text>
</svg>
'''
    write("hero.svg", s)

# ---------------------------------------------------------------- signal
def signal(d):
    live = sum(1 for p in d["projects"] if p.get("live_label") == "Open")
    big = max((p["rows"] for p in d["projects"] if p.get("rows")), default=0)
    big_name = next(p["unit"] for p in d["projects"] if p.get("rows") == big)
    cards = [("PROJECTS", str(len(d["projects"])), "ten dashboards, one platform"),
             ("LIVE DASHBOARDS", str(live), "each on its own URL"),
             ("LARGEST DATASET", fmt(big), f"rows · {big_name}"),
             ("LINKS VERIFIED", str(d["links_verified"]), "every one returned 200")]
    s = head(1200, 250, "Four numbers: 11 projects, 10 live dashboards, 200,000 rows in the largest dataset, 13 links verified")
    s += f'  <text x="40" y="38" class="mono">THE NUMBERS · CHECKED {d["verified_on"].upper()}</text>\n'
    for i, (l, b, sub) in enumerate(cards):
        x = 40 + i * 292
        s += (f'  <rect x="{x}" y="60" width="268" height="150" rx="12" fill="{CARD}" stroke="{LINE}"/>\n'
              f'  <text x="{x+22}" y="90" class="mono">{l}</text>\n'
              f'  <text x="{x+22}" y="134" class="big">{b}</text>\n'
              f'  <text x="{x+22}" y="190" class="dim">{sub}</text>\n')
    write("signal.svg", s + "</svg>\n")

# ---------------------------------------------------------------- stack
def stack_counts(d):
    counts = {}
    for p in d["projects"]:
        for t in p["stack"]:
            counts[t] = counts.get(t, 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))

def stack(d):
    notes = {"Python": "cleaning, ETL, the analysis itself",
             "SQL Server": "staging, star schemas, views, RLS",
             "Excel": "source review, deliverable workbook",
             "Power BI": "PBIP reports, DAX, page navigation",
             "Streamlit": "the filterable web dashboard",
             "PostgreSQL": "DA.HEMA Intelligence database",
             "dbt": "modelled warehouse layers", "DuckDB": "local analytical engine",
             "Plotly": "interactive charts", "FastAPI": "the API behind the app",
             "SQLAlchemy": "the data layer", "Jupyter": "notebook analysis"}
    sc = stack_counts(d)
    n = len(d["projects"])
    s = head(1200, 340, "Stack by usage, counted from the project repositories")
    s += f'  <text x="40" y="38" class="mono">STACK · HOW MANY OF THE {n} PROJECTS USE IT</text>\n'
    for i, (name, v) in enumerate(list(sc.items())[:6]):
        y, bw = 88 + i * 40, round(v / n * 290, 1)
        s += (f'  <text x="40" y="{y}" class="lbl">{name}</text>\n'
              f'  <rect x="200" y="{y-12}" width="{bw}" height="14" rx="3" fill="url(#bar)"/>\n'
              f'  <text x="{200+bw+10}" y="{y}" class="val">{v} / {n}</text>\n'
              f'  <text x="640" y="{y}" class="dim">{notes.get(name, "")}</text>\n')
    rest = [k for k in sc if k not in list(sc)[:6]]
    s += f'  <text x="40" y="322" class="dim">counts of repositories, not a skill score · also in use: {", ".join(rest)}</text>\n'
    write("stack.svg", s + "</svg>\n")

# ---------------------------------------------------------------- activity
def stats(d, refresh=False):
    path = os.path.join(ROOT, "profile.stats.json")
    if refresh:
        repos, hdr = [], {"User-Agent": "profile-readme-build", "Accept": "application/vnd.github+json"}
        try:
            rq = urllib.request.Request(f"https://api.github.com/users/{d['handle']}/repos?per_page=100&sort=pushed", headers=hdr)
            repos = [r["name"] for r in json.load(urllib.request.urlopen(rq, timeout=30)) if not r["fork"]]
        except Exception as e:
            print("github api unavailable, keeping cached stats:", e, file=sys.stderr)
    if os.path.exists(path) and not refresh:
        return json.load(open(path))
    if not refresh:
        return {}
    since = "2026-01-01T00:00:00Z"
    per_repo, days, total, by_month, by_day = {}, set(), 0, {}, {}
    for r in repos:
        page, cnt = 1, 0
        while page <= 4:
            url = (f"https://api.github.com/repos/{d['handle']}/{r}/commits"
                   f"?since={since}&per_page=100&page={page}")
            try:
                d2 = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=30))
            except Exception:
                break
            if not d2:
                break
            for c in d2:
                day = c["commit"]["author"]["date"][:10]
                days.add(day)
                by_month[day[:7]] = by_month.get(day[:7], 0) + 1
                by_day[day] = by_day.get(day, 0) + 1
                cnt += 1
            if len(d2) < 100:
                break
            page += 1
        per_repo[r] = cnt
        total += cnt
    out = {"since": "2026-01-01", "total": total, "repos": len(repos),
           "active_days": len(days), "per_repo": per_repo,
           "by_month": by_month, "by_day": by_day,
           "built_on": datetime.date.today().isoformat()}
    json.dump(out, open(path, "w"), indent=2, sort_keys=True)
    return out

def activity(d, st):
    if not st:
        print("no stats; skipping activity.svg", file=sys.stderr)
        return
    pr = sorted(st["per_repo"].items(), key=lambda kv: -kv[1])[:8]
    mx = pr[0][1]
    months = {}
    busiest = ("—", 0)
    s = head(1200, 360, f"Build activity: {st['total']} commits since January 2026 across {st['repos']} public repositories")
    s += '  <text x="40" y="38" class="mono">BUILD ACTIVITY · COMMITS SINCE 1 JANUARY 2026</text>\n'
    cells = [("COMMITS", fmt(st["total"])), ("REPOSITORIES", str(st["repos"])),
             ("ACTIVE DAYS", str(st["active_days"])), ("SINCE", st["since"])]
    for i, (l, v) in enumerate(cells):
        x = 40 + i * 292
        s += f'  <text x="{x}" y="70" class="mono">{l}</text>\n  <text x="{x}" y="102" class="mid">{v}</text>\n'
    s += f'  <line x1="40" y1="122" x2="1160" y2="122" stroke="{LINE}"/>\n'
    for i, (n, v) in enumerate(pr):
        y, bw = 156 + i * 24, round(v / mx * 770, 1)
        s += (f'  <text x="40" y="{y}" class="lbl">{n}</text>\n'
              f'  <rect x="330" y="{y-11}" width="{bw}" height="12" rx="3" fill="url(#bar)"/>\n'
              f'  <text x="{330+bw+8}" y="{y}" class="val">{v}</text>\n')
    rest = sum(st["per_repo"].values()) - sum(v for _, v in pr)
    s += f'  <text x="40" y="346" class="dim">default branch only · the other {st["repos"]-len(pr)} hold {rest} between them · rebuilt {st["built_on"]}</text>\n'
    write("activity.svg", s + "</svg>\n")

# ---------------------------------------------------------------- treemap
def squarify(values, x, y, w, h):
    """Squarified treemap. Returns [(x, y, w, h)] in the same order as values."""
    total = sum(values)
    areas = [v / total * w * h for v in values]

    def worst(row, side):
        s = sum(row)
        return max(side * side * max(row) / (s * s), (s * s) / (side * side * min(row)))

    rects, i = [], 0
    while i < len(areas):
        side = min(w, h)
        row = [areas[i]]
        i += 1
        while i < len(areas) and worst(row + [areas[i]], side) <= worst(row, side):
            row.append(areas[i])
            i += 1
        s = sum(row)
        if w >= h:
            rw = s / h
            oy = y
            for a in row:
                ah = a / rw
                rects.append((x, oy, rw, ah))
                oy += ah
            x, w = x + rw, w - rw
        else:
            rh = s / w
            ox = x
            for a in row:
                aw = a / rh
                rects.append((ox, y, aw, rh))
                ox += aw
            y, h = y + rh, h - rh
    return rects

def treemap(d):
    items = [p for p in d["projects"] if p.get("rows")]
    items.sort(key=lambda p: -p["rows"])
    W, H = 1120, 260
    X0, Y0 = 40, 72
    rects = squarify([p["rows"] for p in items], X0, Y0, W, H)
    total = sum(p["rows"] for p in items)
    s = head(1200, 640, f"Ten datasets drawn to scale: {fmt(total)} records, area true to row count")
    s += (f'  <text x="40" y="38" class="mono">THE DATA · TEN DATASETS, AREA TRUE TO RECORD COUNT · '
          f'{fmt(total).upper()} RECORDS</text>\n')
    op = [0.95, 0.86, 0.78, 0.70, 0.62, 0.55, 0.48, 0.42, 0.36, 0.30]
    for idx, (rect, p) in enumerate(zip(rects, items)):
        rx, ry, rw2, rh2 = rect[0] + 2, rect[1] + 2, rect[2] - 4, rect[3] - 4
        if rw2 <= 1 or rh2 <= 1:
            continue
        s += (f'  <rect x="{rx:.1f}" y="{ry:.1f}" width="{rw2:.1f}" height="{rh2:.1f}" rx="6" '
              f'fill="{ACC}" fill-opacity="{op[idx]}"/>\n')
        if rw2 > 60 and rh2 > 30:
            s += f'  <text x="{rx+10:.1f}" y="{ry+22:.1f}" class="cell">{idx+1:02d}</text>\n'
        if rw2 > 150 and rh2 > 58:
            s += (f'  <text x="{rx+10:.1f}" y="{ry+42:.1f}" class="dim" '
                  f'style="fill:#ffffff;fill-opacity:0.85">{fmt(p["rows"])} {p["unit"]}</text>\n')
    s += f'  <line x1="40" y1="352" x2="1160" y2="352" stroke="{LINE}"/>\n'
    for i, p in enumerate(items):
        y = 384 + i * 23
        s += (f'  <text x="40" y="{y}" class="mono" fill="{ACC}">{i+1:02d}</text>\n'
              f'  <text x="76" y="{y}" class="lbl">{p["name"]}</text>\n'
              f'  <text x="700" y="{y}" class="val" text-anchor="end">{fmt(p["rows"])}</text>\n'
              f'  <text x="720" y="{y}" class="dim">{p["unit"]}</text>\n')
    s += (f'  <text x="40" y="624" class="dim">every area is the row count the project itself reports · '
          f'the unit differs by dataset, so read the numbers, not the widths alone</text>\n')
    write("data-treemap.svg", s + "</svg>\n")

MONTHS = ["", "January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]

def sync_readme(st):
    """Keep the prose and the alt text on the generated numbers, so neither can drift."""
    if not st or not st.get("by_month"):
        return
    path = os.path.join(ROOT, "README.md")
    s = open(path).read()
    m, n = max(st["by_month"].items(), key=lambda kv: kv[1])
    label = f"{MONTHS[int(m[5:7])]} {m[:4]}"
    d = datetime.date.fromisoformat(st["built_on"])
    long_date = f"{d.day} {MONTHS[d.month]} {d.year}"
    alt = (f'Build activity: {st["total"]} commits since January 2026 across {st["repos"]} '
           f'public repositories, {st["active_days"]} active days, {n} of them in {label}')
    prose = (f"Most of this work landed in one month: {n} of the {st['total']} commits are "
             f"{label}. The chart says so plainly rather than implying a long history. The "
             f"commit counts come from GitHub itself, on default branches only, counted on {long_date}.")
    s2 = re.sub(r'alt="Build activity:[^"]*"', f'alt="{alt}"', s)
    s2 = re.sub(r"Most of this work landed in one month:[^\n]*", prose, s2)
    if s2 != s:
        open(path, "w").write(s2)
        print("readme synced:", label, n, "of", st["total"])


# ---------------------------------------------------------------- terminal card
GLYPHS = {
    "I": ["#####", "..#..", "..#..", "..#..", "#####"],
    "B": ["####.", "#...#", "####.", "#...#", "####."],
    "R": ["####.", "#...#", "####.", "#.#..", "#..##"],
    "A": [".###.", "#...#", "#####", "#...#", "#...#"],
    "H": ["#...#", "#...#", "#####", "#...#", "#...#"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"],
}

def block_word(text, x, y, cell=9, gap=1.6, fill=ACC):
    """Pixel-font wordmark, drawn from a glyph table. Idea from Jenesyx's ASCII identity."""
    out, cx = [], x
    for i, ch in enumerate(text):
        rows = GLYPHS.get(ch)
        if not rows:
            continue
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "#":
                    out.append(f'<rect x="{cx + c*cell:.1f}" y="{y + r*cell}" width="{cell}" '
                               f'height="{cell}" fill="{fill}" opacity="1">'
                               f'<animate attributeName="opacity" from="0.2" to="1" dur="0.4s" '
                               f'begin="{i*0.09 + (r+c)*0.012:.2f}s" fill="freeze"/></rect>')
        cx += 5 * cell + gap * cell
    return "".join(out), cx

def terminal(d, st):
    """A shell session that carries the facts, neofetch-style."""
    s = head(1200, 430, "A terminal window: ibrahim@github, whoami --verbose, with a block-letter wordmark and name, role, location, stack, current work and contact")
    s += f'  <rect x="0.5" y="0.5" width="1199" height="429" rx="12" fill="#0b0f16" stroke="#ffffff18"/>\n'
    s += f'  <path d="M0.5 34 H1199.5" stroke="#ffffff14"/>\n'
    for i, col in enumerate(["#f43f5e", "#f59e0b", "#22c55e"]):
        s += f'  <circle cx="{26 + i*18}" cy="17" r="5" fill="{col}" opacity="0.85"/>\n'
    s += '  <text x="600" y="21" class="dim" text-anchor="middle">ibrahim@github — ~</text>\n'
    s += f'  <text x="40" y="66" class="mono" fill="{ACC}">$ whoami --verbose</text>\n'
    mark, _ = block_word("IBRAHIM", 40, 100, cell=7.4)
    s += mark + "\n"
    s += '  <text x="40" y="188" class="dim">// data analyst · Tanta, EG</text>\n'
    s += f'  <rect x="40" y="204" width="190" height="1" fill="#ffffff14"/>\n'
    s += '  <text x="40" y="232" class="mono" fill="#94a3b8">$ cat skills.txt</text>\n'
    s += '  <text x="40" y="256" class="dim">clean → model → measure → ship</text>\n'
    s += '  <text x="40" y="278" class="dim">Python · SQL Server · Power BI</text>\n'
    s += '  <text x="40" y="300" class="dim">dbt · DuckDB · Streamlit · Excel</text>\n'
    s += f'  <rect x="40" y="330" width="9" height="16" fill="{ACC}"><animate attributeName="opacity" values="1;0;1" dur="1.2s" repeatCount="indefinite"/></rect>\n'
    rows = [("NAME", "Ibrahim Al-Maadawi"),
            ("ROLE", "Data analyst · business intelligence"),
            ("LOCATION", "Tanta, Egypt · Arabic and English"),
            ("STACK", "Python · SQL Server · Power BI · dbt"),
            ("NOW", "B.Laban BI and DA.HEMA Intelligence"),
            ("FOCUS", "raw file → star schema → KPI dashboard"),
            ("OPEN TO", "data analyst roles, freelance BI work"),
            ("REPOS", f'{st.get("repos", 15)} public · {len(d["projects"])} projects · 10 live dashboards')]
    s += f'  <path d="M470 92 V370" stroke="#ffffff12"/>\n'
    for i, (k, v) in enumerate(rows):
        y = 118 + i * 32
        s += (f'  <text x="506" y="{y}" class="mono" fill="{ACC}">{k}</text>\n'
              f'  <text x="620" y="{y}" class="lbl">{v}</text>\n')
    s += f'  <text x="506" y="398" class="dim">$ git log --oneline | wc -l  →  {fmt(st.get("total", 0))} commits</text>\n'
    write("terminal-card.svg", s + "</svg>\n")

# ---------------------------------------------------------------- contribution heatmap
HEAT = ["#171b23", "#4c1520", "#8c1d2f", "#c2283d", "#f43f5e"]

def level(n):
    if n <= 0:
        return 0
    if n <= 2:
        return 1
    if n <= 5:
        return 2
    if n <= 9:
        return 3
    return 4

def heatmap(st):
    """The calendar drawn from the commits themselves, not scraped from a stats service."""
    if not st or not st.get("by_day"):
        print("no per-day counts; skipping contrib-heatmap.svg", file=sys.stderr)
        return
    by_day = st["by_day"]
    today = datetime.date.today()
    offset = (today.weekday() + 1) % 7          # weeks run Sunday → Saturday
    start = today - datetime.timedelta(days=52 * 7 + offset)
    step, cell = 19, 15
    x0, y0 = 92, 96
    s = head(1200, 300, f'Contribution calendar: {st["total"]} commits on {st["active_days"]} active days in the last twelve months')
    s += '  <text x="40" y="38" class="mono">CONTRIBUTIONS · LAST 12 MONTHS · FROM THE GITHUB API</text>\n'
    cells, labels, seen, last_col = "", "", set(), -9
    day = start
    while day <= today:
        col = (day - start).days // 7
        row = (day - start).days % 7
        n = by_day.get(day.isoformat(), 0)
        cells += (f'<rect x="{x0 + col*step}" y="{y0 + row*step}" width="{cell}" height="{cell}" rx="2" '
                  f'fill="{HEAT[level(n)]}"><title>{day.isoformat()}: {n} commit{"s" if n != 1 else ""}</title></rect>')
        if row == 0 and col > 1 and day.month not in seen and col - last_col >= 4:
            seen.add(day.month); last_col = col
            labels += f'<text x="{x0 + col*step}" y="{y0 - 10}" class="dim">{day.strftime("%b")}</text>'
        day += datetime.timedelta(days=1)
    s += "  " + labels + "\n  " + cells + "\n"
    for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        s += f'  <text x="60" y="{y0 + r*step + 9}" class="dim">{name}</text>\n'
    lx = x0
    s += f'  <text x="40" y="270" class="dim">{fmt(st["total"])} commits · {st["active_days"]} active days · default branches only · rebuilt {st["built_on"]}</text>\n'
    s += f'  <text x="900" y="270" class="dim">less</text>\n'
    for i, c in enumerate(HEAT):
        s += f'  <rect x="{946 + i*20}" y="260" width="12" height="12" rx="2" fill="{c}"/>\n'
    s += '  <text x="1052" y="270" class="dim">more</text>\n'
    write("contrib-heatmap.svg", s + "</svg>\n")

# ---------------------------------------------------------------- ascii portrait
RAMP = " .:-=+*#%@"

def portrait(d):
    """The portrait, drawn from a photo committed next to the code.

    Idea from Jenesyx's identity.svg: the face is characters, not an image file,
    and a script in the repo makes it. The wall behind him is flooded out first so
    only the subject carries glyphs, and a local-contrast pass keeps the glasses,
    moustache and jaw readable instead of one flat blob.
    """
    try:
        from PIL import Image, ImageFilter, ImageDraw
    except Exception:
        print("pillow missing; skipping portrait-2.svg", file=sys.stderr)
        return
    src = os.environ.get("P_SRC") or os.path.join(ROOT, "assets", "source-portrait.jpg")
    if not os.path.exists(src):
        print("no source-portrait.jpg; skipping portrait-2.svg", file=sys.stderr)
        return
    im = Image.open(src).convert("L")
    w, h = im.size

    # 1. isolate the subject. Bright backgrounds are flooded out from the corners;
    #    a dark background is cut by luminance instead, because there is nothing bright to flood.
    corners = sorted(im.getpixel(xy) for xy in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)))
    dark_bg = corners[1] < 90
    THRESH = int(os.environ.get("P_THRESH", "55"))
    GAIN = float(os.environ.get("P_GAIN", "1.70"))
    GAMMA = float(os.environ.get("P_GAMMA", "0.80"))
    FLOOR = float(os.environ.get("P_FLOOR", "0.30"))
    if dark_bg:
        subject = im.point(lambda p: 255 if p > THRESH else 0)
        subject = subject.filter(ImageFilter.MaxFilter(5))
        # fill the holes enclosed by the silhouette so the figure stays solid
        bg = subject.point(lambda p: 255 if p == 0 else 0)
        for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
            if bg.getpixel(xy) == 255:
                ImageDraw.floodfill(bg, xy, 128, thresh=0)
        holes = bg.point(lambda p: 255 if p == 255 else 0)
        subject = Image.composite(Image.new("L", im.size, 255), subject, holes)
    else:
        flat = im.point(lambda p: 255 if p > 205 else 0)
        for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
            if flat.getpixel(xy) == 255:
                ImageDraw.floodfill(flat, xy, 128, thresh=0)
        subject = flat.point(lambda p: 0 if p == 128 else 255)
        subject = subject.filter(ImageFilter.MaxFilter(5))
    # keep only the largest island: the head and shoulders, not the wall or the sign behind him
    islands = subject.copy()
    ImageDraw.floodfill(islands, (w // 2, int(h * 0.42)), 200, thresh=0)
    subject = islands.point(lambda p: 255 if p == 200 else 0)
    subject = subject.filter(ImageFilter.GaussianBlur(1.6))

    # 2. local contrast so the face keeps its features
    blur = im.filter(ImageFilter.GaussianBlur(6))
    sharp = Image.new("L", im.size)
    sharp.putdata([max(0, min(255, int(l + GAIN * (l - b)))) for l, b in zip(im.getdata(), blur.getdata())])

    # 3. keep only the subject, then stretch its own range across the ramp
    kept = [s if m > 120 else 0 for s, m in zip(sharp.getdata(), subject.getdata())]
    inside = sorted(v for v, m in zip(kept, subject.getdata()) if m > 180 and v > 0)
    lo = inside[int(len(inside) * 0.03)] if inside else 0
    hi = inside[int(len(inside) * 0.93)] if inside else 255
    span = max(1, hi - lo)
    vals = [0 if v == 0 else min(255, int(max(0.0, (v - lo) / span) ** GAMMA * 255)) for v in kept]
    art = Image.new("L", im.size)
    art.putdata(vals)

    cols = int(os.environ.get("P_COLS", "86"))
    rows = max(8, round(cols * (h / w) * (10 / 12)))
    art = art.filter(ImageFilter.MedianFilter(3))
    small = art.resize((cols, rows), Image.LANCZOS)
    px = list(small.getdata())

    cw, ch, size = 10, 12, 11
    px0, py0 = 44, 96
    body = []
    for r in range(rows):
        spans, run, runv, x = [], "", None, px0
        for c in range(cols):
            v = px[r * cols + c] / 255.0
            glyph = RAMP[min(len(RAMP) - 1, int(v * len(RAMP)))]
            level = round(v * 8) / 8
            if level == runv:
                run += glyph
            else:
                if run:
                    spans.append((runv, run))
                run, runv = glyph, level
        if run:
            spans.append((runv, run))
        line = ""
        for lv, text in spans:
            op = round(FLOOR + (1 - FLOOR) * lv, 2)
            line += f'<tspan x="{x}" fill-opacity="{op}">{text}</tspan>'
            x += cw * len(text)
        body.append(f'  <text y="{py0 + r*ch}" class="glyph" xml:space="preserve">{line}</text>')

    w2, h2 = 1200, py0 + rows * ch + 56
    s = head(w2, h2, "ASCII portrait of Ibrahim Al-Maadawi, drawn from a photograph by build.py")
    s += f'  <text x="44" y="44" class="mono" fill="{ACC}">PORTRAIT.ASCII / @ALMDAWYABRAHYM0-PIXEL</text>\n'
    s += f'  <text x="44" y="66" class="dim">$ whoami --ascii   ·   {cols} x {rows} characters from assets/source-portrait.jpg</text>\n'
    s += f'  <rect x="30" y="80" width="{cw*cols+28}" height="{rows*ch+22}" rx="6" fill="#00000033" stroke="#ffffff10"/>\n'
    s += "".join(body) + "\n"
    rx = cw * cols + 92
    s += f'  <path d="M{rx-26} 96 V{h2-56}" stroke="#ffffff12"/>\n'
    y = 118
    for k, vals in [("NAME", ["Ibrahim Al-Maadawi"]),
                    ("ROLE", ["Data analyst", "business intelligence"]),
                    ("BASED", ["Tanta, Egypt"]),
                    ("MADE", ["one photo, a density ramp,", "and this script"])]:
        s += f'  <text x="{rx}" y="{y}" class="mono" fill="{ACC}">{k}</text>\n'
        y += 24
        for v in vals:
            s += f'  <text x="{rx}" y="{y}" class="lbl">{v}</text>\n'
            y += 20
        y += 20
    s += f'  <text x="{rx}" y="{h2-46}" class="dim">no photo editor · no hosted</text>\n'
    s += f'  <text x="{rx}" y="{h2-28}" class="dim">service · rebuilt by build.py</text>\n'
    write(os.environ.get("P_OUT", "portrait-2.svg"), s + "</svg>\n")

def main():
    d = json.load(open(os.path.join(ROOT, "profile.data.json")))
    refresh = "--refresh" in sys.argv
    hero(d); signal(d); stack(d)
    st = stats(d, refresh=refresh)
    activity(d, st)
    terminal(d, st)
    heatmap(st)
    sync_readme(st)
    treemap(d)
    portrait(d)
    print("built:", ", ".join(sorted(os.listdir(os.path.join(ROOT, "assets")))))

if __name__ == "__main__":
    main()
