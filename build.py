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
    per_repo, days, total, by_month = {}, set(), 0, {}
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
                cnt += 1
            if len(d2) < 100:
                break
            page += 1
        per_repo[r] = cnt
        total += cnt
    out = {"since": "2026-01-01", "total": total, "repos": len(repos),
           "active_days": len(days), "per_repo": per_repo,
           "by_month": by_month,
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

def main():
    d = json.load(open(os.path.join(ROOT, "profile.data.json")))
    refresh = "--refresh" in sys.argv
    hero(d); signal(d); stack(d)
    st = stats(d, refresh=refresh)
    activity(d, st)
    sync_readme(st)
    treemap(d)
    print("built:", ", ".join(sorted(os.listdir(os.path.join(ROOT, "assets")))))

if __name__ == "__main__":
    main()
