"""One small looping scene per project: python cards.py ../assets"""
import random
import sys

from kit import *

W, H, CX, CY = 840, 340, 420, 170
B, Q, C, A, V, G = HUES


def card(name, body, css, tint):
    d = glow("a", tint, .42) + glow("d", tint, .9)
    open(f"{sys.argv[1]}/{name}.svg", "w").write(doc(W, H, f'<ellipse cx="{CX}" cy="{CY}" rx="460" ry="270" fill="url(#a)"/>' + body, css, d, name))


def gemm():
    """Isometric field of blocks; tiles rise in a wave from the corner."""
    s, n, out, css = 25, 10, [], "@keyframes u{0%,55%,100%{transform:translateY(0)}22%{transform:translateY(-34px)}}@keyframes l{0%,55%,100%{opacity:0}22%{opacity:1}}"
    for i in range(n):
        for j in range(n):
            x, y = CX + (i - j) * s, 62 + (i + j) * s * .5
            d = f"-{6 - ((i // 2 + j // 2) * .42 + .05 * ((i + j) % 2)) % 6:.2f}s"
            m = s * .92
            top = f"M{x:.0f} {y - m * .5:.1f}L{x + m:.1f} {y:.1f}L{x:.0f} {y + m * .5:.1f}L{x - m:.1f} {y:.1f}Z"
            out.append(f'<g style="animation:u 6s ease-in-out {d} infinite"><path d="M{x - m:.1f} {y:.1f}L{x} {y + m * .5:.1f}V{y + m * .5 + 40:.1f}L{x - m:.1f} {y + 40:.1f}Z" fill="#101d4d"/><path d="M{x + m:.1f} {y:.1f}L{x} {y + m * .5:.1f}V{y + m * .5 + 40:.1f}L{x + m:.1f} {y + 40:.1f}Z" fill="#0b1436"/>'
                       f'<path d="{top}" fill="#2a448f"/><path d="{top}" fill="{Q}" style="animation:l 6s ease-in-out {d} infinite"/></g>')
    card("gpu-systems", "".join(out), css, Q)


def crew():
    """Five agents on a loop; work passes round until the test turns green."""
    names, cols, R1 = ["Detective", "Planner", "Coder", "Tester", "Critic"], [C, A, B, Q, V], 112
    o = [f'<ellipse cx="{CX}" cy="{CY - 6}" rx="250" ry="{R1}" fill="none" stroke="{LINE}" stroke-width="3"/>']
    fr = "".join(f"{100 * k / 60:.2f}%{{transform:translate({CX + 250 * math.sin(TAU * k / 60):.1f}px,{CY - 6 - R1 * math.cos(TAU * k / 60):.1f}px)}}" for k in range(61))
    css = f"@keyframes go{{{fr}}}@keyframes on{{0%{{opacity:1}}22%,100%{{opacity:.0}}}}"
    for k in range(9, -1, -1):
        o.append(f'<circle r="{9 - k * .7:.1f}" fill="#fff" opacity="{1 - k / 10:.1f}" style="animation:go 7.5s linear -{7.5 - k * .045:.3f}s infinite"/>')
    for i, (n, c) in enumerate(zip(names, cols)):
        x, y = CX + 250 * math.sin(TAU * i / 5), CY - 6 - R1 * math.cos(TAU * i / 5)
        w = width(n, 27, 600) + 44
        r = f'x="{x - w / 2:.0f}" y="{y - 26:.0f}" width="{w:.0f}" height="52" rx="26"'
        lit = f'style="animation:on 7.5s linear -{(7.5 - 1.5 * i) % 7.5:.2f}s infinite"'
        o.append(f'<rect {r} fill="{BG}" stroke="{c}" stroke-width="2.5"/>' + text(n, x, y + 9, 27, INK, 600, "middle") + f'<g {lit}><rect {r} fill="{c}"/>' + text(n, x, y + 9, 27, BG, 600, "middle") + '</g>')
    card("fixcrew", "".join(o), css, B)


def terrain():
    """Contour lines breathing outwards while the satellite scans across."""
    o, rnd = [], random.Random(3)
    ph = [rnd.random() * TAU for _ in range(5)]
    css = "@keyframes c{0%,100%{opacity:.25}50%{opacity:1}}@keyframes s{0%,100%{transform:translateX(-250px)}50%{transform:translateX(250px)}}"
    for cx, cy, base, n in ((300, 185, 20, 9), (575, 150, 14, 7)):
        for k in range(n, 0, -1):
            pts = []
            for i in range(73):
                a = TAU * i / 72
                r = (base + k * 15.5) * (1 + .13 * math.sin(2 * a + ph[0] + cx) + .08 * math.sin(3 * a + ph[1] + k * .18) + .04 * math.sin(5 * a + ph[2]))
                pts.append(f"{cx + r * 1.25 * math.cos(a):.1f} {cy + r * .82 * math.sin(a):.1f}")
            f = k / n
            o.append(f'<path d="M{"L".join(pts)}Z" fill="#0c1a3c" fill-opacity=".55" stroke="{A if f < .35 else Q if f < .7 else B}" stroke-width="2.5" style="animation:c 5s ease-in-out -{5 - k * .42:.2f}s infinite"/>')
    o.append(f'<g style="animation:s 9s ease-in-out infinite"><rect x="{CX - 70}" y="0" width="140" height="{H}" fill="#fff" opacity=".07"/><path d="M{CX - 70} 0V{H}M{CX + 70} 0V{H}" stroke="#fff" stroke-opacity=".65" stroke-width="2"/></g>')
    card("satellite-landcover", "".join(o), css, Q)


def morphemes():
    """evlerimizden comes apart where the morphemes end."""
    parts, cols, sz = ["ev", "ler", "imiz", "den"], [C, A, Q, B], 98
    ws = [width(p, sz, 700) for p in parts]
    x, o, css = CX - sum(ws) / 2, [], ""
    for i, (p, w, c) in enumerate(zip(parts, ws, cols)):
        dx = (i - 1.5) * 44
        css += f"@keyframes m{i}{{0%,18%,92%,100%{{transform:translateX(0)}}38%,72%{{transform:translateX({dx}px)}}}}"
        o.append(f'<g style="animation:m{i} 7s cubic-bezier(.6,0,.3,1) infinite"><rect x="{x - 15:.0f}" y="96" width="{w + 30:.0f}" height="144" rx="18" fill="{c}" fill-opacity=".16" stroke="{c}" stroke-width="2.5" style="animation:sh 7s infinite"/>' + text(p, x, 203, sz, INK, 700) + "</g>")
        x += w
    card("turktok", "".join(o), css + "@keyframes sh{0%,18%,92%,100%{opacity:0}38%,72%{opacity:1}}", C)


def suspects():
    """Eighteen candidates; the search settles on one."""
    o, n = [], 18
    order = [0, 11, 4, 15, 8, 2]
    css = "@keyframes k{0%{opacity:0;r:8px}3%,14%{opacity:1;r:17px}18%,100%{opacity:0;r:8px}}@keyframes q{0%{opacity:0}3%,14%{opacity:.9}18%,100%{opacity:0}}@keyframes t{to{transform:rotate(360deg)}}"
    for i in range(n):
        x, y = CX + 285 * math.sin(TAU * i / n), CY - 118 * math.cos(TAU * i / n)
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="#5d74b8"/>')
        if i in order:
            d = f"animation-delay:-{(12 - 2 * order.index(i)) % 12}s"
            c = HUES[order.index(i) % 5]
            o.append(f'<path d="M{CX} {CY}L{x:.1f} {y:.1f}" stroke="{c}" stroke-width="3" style="animation:q 12s infinite;{d};opacity:0"/><circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{c}" style="animation:k 12s infinite;{d};opacity:0"/>')
    o.append(f'<circle cx="{CX}" cy="{CY}" r="58" fill="#0d1840" stroke="{V}" stroke-width="2.5"/><circle cx="{CX}" cy="{CY}" r="72" fill="none" stroke="{V}" stroke-opacity=".6" stroke-width="3" stroke-dasharray="70 43" style="transform-origin:{CX}px {CY}px;animation:t 9s linear infinite"/>' + text("?", CX, CY + 25, 72, INK, 700, "middle"))
    card("name-that-llm", "".join(o), css, V)


def timetable():
    """Sessions drop into the week; one clashes, backs out and finds a free slot."""
    cw, rh, x0, y0 = 132, 58, CX - 330, 58
    o = [text(d, x0 + cw * (i + .5), 42, 24, SOFT, 500, "middle") for i, d in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri"))]
    o += [f'<rect x="{x0 + cw * i + 5}" y="{y0 + rh * j + 4}" width="{cw - 10}" height="{rh - 8}" rx="10" fill="#0d1840"/>' for i in range(5) for j in range(4)]
    css = ""
    for k, (c, r, n, col) in enumerate(((0, 0, 2, B), (1, 1, 1, Q), (2, 0, 1, V), (3, 2, 2, B), (4, 0, 2, Q), (0, 3, 1, A), (2, 2, 2, V), (1, 3, 1, B))):
        t = 4 + k * 5
        css += f"@keyframes d{k}{{0%,{t}%{{transform:translateY(-46px);opacity:0}}{t + 6}%,92%{{transform:none;opacity:1}}98%,100%{{transform:none;opacity:0}}}}"
        o.append(f'<rect x="{x0 + cw * c + 5}" y="{y0 + rh * r + 4}" width="{cw - 10}" height="{rh * n - 8}" rx="10" fill="{col}" style="animation:d{k} 10s ease-out infinite"/>')
    css += (f"@keyframes x{{0%,48%{{transform:translate(0,-46px);opacity:0;fill:{C}}}53%,62%{{transform:none;opacity:1;fill:{C}}}"
            f"72%,92%{{transform:translate({cw * 2}px,{-rh}px);opacity:1;fill:{A}}}98%,100%{{transform:translate({cw * 2}px,{-rh}px);opacity:0;fill:{A}}}}}")
    o.append(f'<rect x="{x0 + cw + 5}" y="{y0 + rh + 4}" width="{cw - 10}" height="{rh - 8}" rx="10" fill="{C}" style="animation:x 10s ease-in-out infinite"/>')
    card("timetable", "".join(o), css, B)


gemm(); crew(); terrain(); morphemes(); suspects(); timetable()
