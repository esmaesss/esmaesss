"""The tools panel: python stack.py out.svg. Each group is a constellation: code brackets,
a neural network, a browser window and a cloud. Marks come from Simple Icons (CC0) and Devicon (MIT)."""
import colorsys
import json
import random
import sys

from kit import *

G = json.load(open(os.path.join(HERE, "icons.json")))
names, W = list(G), 1680


def lit(h):
    """Brand colour, lifted where it would vanish on the dark ground."""
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    if .2126 * r + .7152 * g + .0722 * b > .38:
        return "#" + h
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    if s < .15 or l < .06:
        return "#e9edfa"
    return "#" + "".join(f"{round(v * 255):02x}" for v in colorsys.hls_to_rgb(hh, .68, min(s, .85)))


def mark(it,x,y,s,extra=''):
    k=s/it['box']
    return f'<g transform="translate({x-s/2:.1f} {y-s/2:.1f}) scale({k:.4f})" fill="{lit(it["hex"])}" {extra}>'+''.join(f'<path d="{p}"/>' for p in it['paths'])+'</g>'


def stars(H,n,seed=3):
    r=random.Random(seed)
    return ''.join(f'<circle cx="{r.uniform(0,W):.0f}" cy="{r.uniform(0,H):.0f}" r="{r.choice((1,1.3,2))}" fill="#b9c8ff" class="t{r.randrange(3)}"/>' for _ in range(n))


TW="@keyframes tw{0%,100%{opacity:.1}50%{opacity:.7}}"+''.join(f'.t{i}{{animation:tw {4+i*1.7}s ease-in-out -{i*2}s infinite}}' for i in range(3))


def sky():
    H=1120
    F=[
     ([(-215,-120),(-330,0),(-215,120),(70,-135),(0,0),(-70,135),(215,-120),(330,0),(215,120)],[(0,1),(1,2),(3,4),(4,5),(6,7),(7,8)]),
     ([(-320,-75),(-320,75),(-110,-140),(-110,0),(-110,140),(110,-140),(110,0),(110,140),(320,0)],[(a,c) for a in(0,1) for c in(2,3,4)]+[(a,c) for a in(2,3,4) for c in(5,6,7)]+[(a,8) for a in(5,6,7)]),
     ([(-300,-140),(-100,-140),(100,-140),(300,-140),(300,0),(300,140),(0,140),(-300,140),(-300,0)],[(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,0),(8,4)]),
     ([(-310,60),(-225,-60),(-90,-140),(90,-125),(215,-45),(315,65),(170,140),(0,140),(-170,140)],[(i,(i+1)%9) for i in range(9)])]
    css=[TW,"@keyframes ln{0%{stroke-dashoffset:100}22%,82%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}@keyframes st{0%,30%,100%{transform:scale(1)}8%{transform:scale(1.22)}}@keyframes hl{0%,35%,100%{opacity:.35}8%{opacity:1}}"]
    b=[stars(H,190),f'<circle cx="420" cy="260" r="620" fill="url(#g0)"/><circle cx="1260" cy="260" r="620" fill="url(#g1)"/><circle cx="420" cy="820" r="620" fill="url(#g2)"/><circle cx="1260" cy="820" r="620" fill="url(#g3)"/>']
    defs=''.join(glow(f'g{i}',HUES[i],.2) for i in range(4))
    T=12
    for k,g in enumerate(names):
        cx,cy=(420,1260)[k%2],(245,790)[k//2]; P,E=F[k]; c=HUES[k]
        for j,(u,v) in enumerate(E):
            (x0,y0),(x1,y1)=P[u],P[v]
            q=f'd="M{cx+x0} {cy+y0}L{cx+x1} {cy+y1}" fill="none" stroke="{c}"'
            b.append(f'<path {q} stroke-width="1.5" stroke-opacity=".28"/><path {q} stroke-width="3" pathLength="100" stroke-dasharray="100" style="animation:ln {T}s ease-in-out -{T-(k*.8+j*3/len(E)):.2f}s infinite"/>')
        for i,(it,(x,y)) in enumerate(zip(G[g],P)):
            dl=f'animation-delay:-{T-(k*.8+i*.33):.2f}s'; X,Y=cx+x,cy+y; col=lit(it['hex'])
            defs+=glow(f's{k}{i}',col,.6)
            w=width(it['name'],25,500)
            b.append(f'<circle cx="{X}" cy="{Y}" r="78" fill="url(#s{k}{i})" style="animation:hl {T}s ease-in-out infinite;{dl}"/><g style="transform-origin:{X}px {Y}px;animation:st {T}s ease-in-out infinite;{dl}"><circle cx="{X}" cy="{Y}" r="37" fill="{BG}" stroke="{col}" stroke-width="2"/>{mark(it,X,Y,42)}</g>'
                     f'<rect x="{X-w/2-8:.0f}" y="{Y+41}" width="{w+16:.0f}" height="34" rx="10" fill="{BG}" fill-opacity=".75"/>'+text(it['name'],X,Y+66,25,INK,500,'middle'))
        b.append(text(g,cx,cy+270,32,c,600,'middle'))
    open(sys.argv[1],'w').write(doc(W,H,''.join(b),''.join(css),defs,'Technologies as constellations'))


sky()
