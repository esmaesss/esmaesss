"""A turning globe whose surface is written in Old Turkic letters, with projects in orbit."""
import random
import sys

from kit import *

W, H, R = 1680, 760, 262
CX, CY, TILT = 1112, 380, math.radians(20)
rnd = random.Random(7)
f = TTFont(os.path.join(HERE, "fonts", "NotoSansOldTurkic.ttf"))
gs, cm, em = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
runes = [c for c in range(0x10C00, 0x10C49) if c in cm]
css, defs, body = [], [], []
for i, c in enumerate(runes):
    g = gs[cm[c]]; p = SVGPathPen(gs, ntos=lambda v: str(round(v)))
    g.draw(TransformPen(p, (100 / em, 0, 0, -100 / em, -g.width * 50 / em, 36)))
    defs.append(f'<path id="r{i}" d="{p.getCommands()}"/>')

# every latitude shares one keyframe track; a letter's longitude is just its delay
SPIN, ROWS, N = 48, 13, 24
for k in range(ROWS):
    lat = math.radians(-78 + 156 * k / (ROWS - 1))
    y0, r = math.sin(lat), math.cos(lat)
    fr = []
    for s in range(N + 1):
        t = TAU * s / N
        x, z = r * math.sin(t), r * math.cos(t)
        y, zz = y0 * math.cos(TILT) - z * math.sin(TILT) * -1, z * math.cos(TILT) - y0 * math.sin(TILT)
        sx = max(.10, abs(math.cos(t)) * .9 + .1 * r)
        q = (zz + 1) / 2
        o = .05 + .95 * max(0, zz) ** .7 if zz > 0 else .05 + .10 * (1 + zz)
        size = .20 + .15 * q
        fr.append(f"{100 * s / N:.2f}%{{transform:translate({x * R:.1f}px,{y * R:.1f}px) scale({size * sx * (1 if math.cos(t) > 0 else -1):.3f},{size:.3f});opacity:{o:.2f}}}")
    css.append(f"@keyframes g{k}{{{''.join(fr)}}}.g{k}{{animation:g{k} {SPIN}s linear infinite}}")
    n = max(5, round(30 * r))
    for j in range(n):
        u = (j + .5 * (k % 2)) / n
        c = HUES[2] if rnd.random() < .06 else HUES[1] if rnd.random() < .30 else "#8fadff" if rnd.random() < .5 else HUES[0]
        body.append(f'<use href="#r{rnd.randrange(len(runes))}" class="g{k}" fill="{c}" style="animation-delay:-{u * SPIN:.2f}s"/>')
globe = f'<g transform="translate({CX} {CY}) rotate(-14)">{"".join(body)}</g>'

# orbits: ellipse + satellites with labels; the far half is drawn behind the globe
orbits = [(392, 104, -16, 26, ["gpu-systems", "FixCrew"], HUES[1]), (436, 150, 17, 38, ["TurkTok", "Name That LLM"], HUES[2]),
          (424, 66, 4, 32, ["satellite-landcover", "MemeScout"], HUES[3])]
back, front = [], []
for i, (a, b, rot, dur, names, col) in enumerate(orbits):
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    base = f'transform="translate({CX} {CY}) rotate({rot})" fill="none" stroke="{col}"'
    back.append(f'<path {base} stroke-opacity=".22" stroke-width="1.5" d="M{-a} 0A{a} {b} 0 0 1 {a} 0"/>')
    front.append(f'<path {base} stroke-opacity=".6" stroke-width="2" d="M{-a} 0A{a} {b} 0 0 0 {a} 0"/>')
    fr, ff, bb = [], [], []
    for s in range(49):
        t = TAU * s / 48
        x, y = a * math.cos(t), b * math.sin(t)
        fr.append(f"{100 * s / 48:.2f}%{{transform:translate({CX + x * cr - y * sr:.1f}px,{CY + x * sr + y * cr:.1f}px) scale({.86 + .14 * math.sin(t):.3f})}}")
    css.append(f"@keyframes o{i}{{{''.join(fr)}}}.o{i}{{animation:o{i} {dur}s linear infinite}}")
    css.append(f"@keyframes f{i}{{0%,50%{{opacity:1}}50.01%,99.99%{{opacity:0}}100%{{opacity:1}}}}@keyframes b{i}{{0%,50%{{opacity:0}}50.01%,99.99%{{opacity:.38}}100%{{opacity:0}}}}")
    for j, nm in enumerate(names):
        d = f"animation-delay:-{dur * (j / len(names) + .13 * i):.1f}s"
        w = width(nm, 27, 500)
        sat = (f'<circle r="26" fill="url(#s{i})"/><circle r="7" fill="{col}"/><circle r="3" fill="#fff"/>'
               f'<rect x="{-w / 2 - 14:.0f}" y="18" width="{w + 28:.0f}" height="42" rx="21" fill="{BG}" fill-opacity=".82"/>' + text(nm, 0, 48, 27, INK, 500, "middle"))
        for lst, kf in ((front, "f"), (back, "b")):
            lst.append(f'<g style="animation:{kf}{i} {dur}s linear infinite;{d}"><g class="o{i}" style="{d}">{sat}</g></g>')
    defs.append(glow(f"s{i}", col, .8))

stars = "".join(f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, H):.0f}" r="{rnd.choice((1, 1, 1.4, 2))}" fill="#b9c8ff" class="t{rnd.randrange(3)}"/>' for _ in range(110))
css.append("@keyframes tw{0%,100%{opacity:.12}50%{opacity:.75}}" + "".join(f".t{i}{{animation:tw {4 + i * 1.7}s ease-in-out -{i * 2}s infinite}}" for i in range(3)))
defs += [glow("halo", HUES[0], .55), glow("halo2", HUES[1], .28),
         f'<radialGradient id="ball" cx=".36" cy=".3" r=".8"><stop offset="0" stop-color="#1c3488"/><stop offset=".55" stop-color="#0c1744"/><stop offset="1" stop-color="#060a1c"/></radialGradient>',
         f'<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9db7ff"/><stop offset=".45" stop-color="#4f7dff" stop-opacity=".25"/><stop offset="1" stop-color="{HUES[1]}" stop-opacity=".7"/></linearGradient>']
name = (text("Esma", 100, 330, 168, INK, 700, track=-4) + text("Çalış", 100, 494, 168, INK, 700, track=-4)
        + text("Machine learning", 106, 580, 42, SOFT) + text("and GPU systems", 106, 634, 42, SOFT))
out = doc(W, H, f'{stars}<circle cx="{CX}" cy="{CY}" r="620" fill="url(#halo)"/><circle cx="{CX + 260}" cy="{CY + 240}" r="430" fill="url(#halo2)"/>'
          + "".join(back) + f'<circle cx="{CX}" cy="{CY}" r="{R + 14}" fill="url(#ball)" fill-opacity=".93" stroke="url(#rim)" stroke-width="2"/>'
          + globe + "".join(front) + name, "".join(css), "".join(defs), "Esma Çalış, machine learning and GPU systems")
open(sys.argv[1], "w").write(out)
