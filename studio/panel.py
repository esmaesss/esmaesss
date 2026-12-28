"""python panel.py data.json out.svg : the live dial."""
import datetime as dt
import json
import sys

from kit import *

D = json.load(open(sys.argv[1]))
W, H, CX, CY = 1680, 1000, 840, 500
css, defs, b = [], [], []
langs = D["languages"][:5]
color = {n: HUES[i] for i, (n, _) in enumerate(langs)}
hue = lambda n: color.get(n, HUES[5])
defs += [glow("core", HUES[0], .6), glow("teal", HUES[1], .22), glow("warm", HUES[2], .16),
         '<radialGradient id="disc" cx=".4" cy=".3" r=".8"><stop offset="0" stop-color="#1a2b6b"/><stop offset="1" stop-color="#090f28"/></radialGradient>']
b.append(f'<circle cx="{CX}" cy="{CY}" r="720" fill="url(#core)" opacity=".55"/><circle cx="1500" cy="140" r="560" fill="url(#teal)"/><circle cx="140" cy="900" r="560" fill="url(#warm)"/>')

# ring 1: a year of days as rays. A beam circles once every 16 s and each ray flares as it passes.
T, year = 16, D["year"]
n, peak = len(year), max(max(c for _, c in year), 1)
r0 = 352
css.append(f"@keyframes ray{{0%{{opacity:1;stroke:#fff}}30%,94%{{opacity:.8;stroke:var(--k)}}100%{{opacity:1;stroke:#fff}}}}.y{{animation:ray {T}s linear infinite}}"
           f"@keyframes nil{{0%{{opacity:1}}14%,100%{{opacity:.35}}}}.z{{animation:nil {T}s linear infinite}}"
           f"@keyframes turn{{to{{transform:rotate(360deg)}}}}.c{{transform-origin:{CX}px {CY}px}}")
for i, (d, c) in enumerate(year):
    a = (i + .5) / n
    v = math.sqrt(c / peak)
    L = 16 + 74 * v if c else 5
    x0, y0 = pt(CX, CY, r0, a); x1, y1 = pt(CX, CY, r0 + L, a)
    col = HUES[2] if i == n - 1 else HUES[1] if v > .55 else "#6f98ff" if c else "#4a5c93"
    b.append(f'<path class="{"y" if c else "z"}" style="animation-delay:{a * T - T:.2f}s;--k:{col}" stroke="{col}" stroke-width="{4.6 if c else 2.4}" stroke-linecap="round" d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}"/>')
wedge = "".join(f'<path d="{arc(CX, CY, r0 + 45, 1 - k * .0045, 1.0)}" stroke="#7fa0ff" stroke-opacity=".011" stroke-width="104" fill="none"/>' for k in range(1, 33))
b.append(f'<g class="c" style="animation:turn {T}s linear infinite">{wedge}</g>')
for i, (d, _) in enumerate(year):
    day = dt.date.fromisoformat(d)
    if day.day == 1:
        x, y = pt(CX, CY, r0 + 116, (i + 14) / n)
        b.append(text(day.strftime("%b"), x, y + 9, 25, SOFT, 500, "middle"))

# ring 2: languages. Dashes flow along each arc.
b.append(f'<circle cx="{CX}" cy="{CY}" r="300" fill="none" stroke="{LINE}" stroke-width="30" stroke-opacity=".55"/>')
tot, a = sum(s for _, s in D["languages"]), 0
rest = max(0, 1 - sum(s for _, s in langs))
css.append("@keyframes flow{to{stroke-dashoffset:-88}}.f{animation:flow 3.2s linear infinite}")
arcs = []
for nm, s in langs + ([("Other", rest)] if rest > .01 else []):
    g = .004
    p = arc(CX, CY, 300, a + g, a + s - g)
    arcs.append(f'<path d="{p}" stroke="{hue(nm)}" stroke-width="30" fill="none"/><path class="f" d="{p}" stroke="#fff" stroke-opacity=".5" stroke-width="4" stroke-dasharray="22 66" stroke-linecap="round" fill="none"/>')
    a += s
b.append(f'<g class="c" style="animation:turn 90s linear infinite reverse">{"".join(arcs)}</g>')

# ring 3: one moon per public repository, sized by commits, coloured by main language
repos = sorted(D["repo_list"], key=lambda r: -r["commits"])
top = max([r["commits"] for r in repos] + [1])
for ring, (rad, dur, rev) in enumerate(((242, 60, ""), (196, 44, "reverse"))):
    mine = repos[ring::2]
    b.append(f'<circle cx="{CX}" cy="{CY}" r="{rad}" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
    o = []
    for j, r in enumerate(mine):
        x, y = pt(CX, CY, rad, j / len(mine))
        q = 5 + 11 * math.sqrt(r["commits"] / top)
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{q * 1.9:.1f}" fill="{hue(r["lang"])}" opacity=".2"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{q:.1f}" fill="{hue(r["lang"])}"/><circle cx="{x - q * .3:.1f}" cy="{y - q * .3:.1f}" r="{q * .3:.1f}" fill="#fff" opacity=".75"/>')
    b.append(f'<g class="c" style="animation:turn {dur}s linear infinite {rev}">{"".join(o)}</g>')

# centre: the streak, with a pulse
css.append(f"@keyframes pulse{{0%{{transform:scale(1);opacity:.7}}100%{{transform:scale(1.32);opacity:0}}}}.p{{animation:pulse 4s ease-out infinite}}")
b.append("".join(f'<circle class="c p" style="animation-delay:-{k * 2}s" cx="{CX}" cy="{CY}" r="144" fill="none" stroke="{HUES[0]}" stroke-width="2"/>' for k in range(2)))
b.append(f'<circle cx="{CX}" cy="{CY}" r="146" fill="url(#disc)" stroke="{HUES[0]}" stroke-opacity=".7" stroke-width="2"/>')
b.append(text(f"{D['current']}", CX, CY + 40, 158, INK, 700, "middle", -4) + text("day streak", CX, CY + 92, 34, SOFT, 400, "middle"))

# numbers on the left, languages on the right
def stat(y, v, l, col):
    b.append(f'<circle cx="82" cy="{y - 32}" r="7" fill="{col}"/>' + text(f"{v:,}", 108, y, 92, INK, 700, track=-2) + text(l, 110, y + 46, 32, SOFT))
stat(210, D["commits"], "commits", HUES[1])
stat(400, D["contributions"], "in the last year", HUES[0])
stat(590, D["repos"], "public repos", HUES[3])
stat(780, D["longest"], "longest streak", HUES[2])
X, LW = 1355, 255
b.append(text("Languages", X, 190, 32, SOFT))
for i, (nm, s) in enumerate(langs):
    y = 290 + i * 122
    b.append(f'<rect x="{X}" y="{y + 20}" width="{LW}" height="7" rx="3.5" fill="{LINE}"/><rect x="{X}" y="{y + 20}" width="{max(7, LW * s / langs[0][1]):.0f}" height="7" rx="3.5" fill="{hue(nm)}"/>'
             + text(nm, X, y, 34, INK, 500) + text(f"{s * 100:.0f}%", X + LW, y, 34, hue(nm), 600, "end"))
u = dt.date.fromisoformat(D["updated"])
b.append(text(f"Updated {u.day} {u:%b %Y}", W - 70, 936, 26, SOFT, 400, "end"))
open(sys.argv[2], "w").write(doc(W, H, "".join(b), "".join(css), "".join(defs), "GitHub activity of Esma Çalış"))
