"""Generates the city-lights galaxy header and footer for the spruceworld profile.
Usage: python3 city.py <out_dir>
Fonts: Inter Display (Black, Medium), converted to outlines so GitHub renders them exactly."""
import math, random, sys, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
FD = "/usr/share/fonts/opentype/inter/"
F_BLACK = TTFont(FD + "InterDisplay-Black.otf")
F_MED = TTFont(FD + "InterDisplay-Medium.otf")

# city-light palette (from the night-city profile photo)
SODIUM = "#ffb54a"   # orange street lamps
YELLOW = "#ffd970"
WARM = "#fff1d6"     # warm white windows
COOL = "#e6eeff"     # cool white LEDs
RED = "#ff4a3d"      # tail lights / beacons
GREEN = "#8dffb4"    # rare signage


def text_path(font, text, size, tracking=0.0, space=None):
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    s = size / font["head"].unitsPerEm
    pen = SVGPathPen(gs)
    x = 0.0
    for ch in text:
        name = cmap.get(ord(ch))
        if name is None:
            continue
        gs[name].draw(TransformPen(pen, (s, 0, 0, -s, x, 0)))
        x += gs[name].width * s + (tracking if ch != " " or space is None else space)
    return pen.getCommands(), x - tracking


def f1(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def pick(rnd, t):
    """Light colour by distance from the core: warm downtown, mixed suburbs, sparse edges."""
    r = rnd.random()
    if t < 0.15:
        return WARM if r < 0.55 else (YELLOW if r < 0.85 else SODIUM)
    if r < 0.40: return SODIUM
    if r < 0.62: return YELLOW
    if r < 0.82: return WARM
    if r < 0.90: return COOL
    if r < 0.97: return RED
    return GREEN


STYLE = """<style>
.fl{animation:fl 5s ease-in-out infinite}
.bk{animation:bk 2.4s steps(1) infinite}
.tw{animation:tw 6s ease-in-out infinite}
@keyframes fl{0%,100%{opacity:1}50%{opacity:.35}}
@keyframes bk{0%,62%{opacity:1}63%,100%{opacity:.12}}
@keyframes tw{0%,100%{opacity:.2}50%{opacity:.9}}
@media (prefers-reduced-motion:reduce){.fl,.bk,.tw{animation:none}}
</style>"""

DEFS = f"""
<radialGradient id="core"><stop offset="0" stop-color="#fff6e6" stop-opacity=".9"/><stop offset=".18" stop-color="{YELLOW}" stop-opacity=".45"/><stop offset=".5" stop-color="{SODIUM}" stop-opacity=".12"/><stop offset="1" stop-color="{SODIUM}" stop-opacity="0"/></radialGradient>
<radialGradient id="haze"><stop offset="0" stop-color="{SODIUM}" stop-opacity=".10"/><stop offset="1" stop-color="{SODIUM}" stop-opacity="0"/></radialGradient>
<radialGradient id="bloomW"><stop offset="0" stop-color="{WARM}" stop-opacity=".55"/><stop offset="1" stop-color="{WARM}" stop-opacity="0"/></radialGradient>
<radialGradient id="bloomY"><stop offset="0" stop-color="{SODIUM}" stop-opacity=".5"/><stop offset="1" stop-color="{SODIUM}" stop-opacity="0"/></radialGradient>
<radialGradient id="bloomR"><stop offset="0" stop-color="{RED}" stop-opacity=".6"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>
<radialGradient id="bloomG"><stop offset="0" stop-color="{GREEN}" stop-opacity=".35"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>
<radialGradient id="glowGround" cx="50%" cy="100%" r="70%"><stop offset="0" stop-color="{SODIUM}" stop-opacity=".16"/><stop offset=".5" stop-color="{SODIUM}" stop-opacity=".04"/><stop offset="1" stop-color="{SODIUM}" stop-opacity="0"/></radialGradient>
"""
BLOOM = {WARM: "bloomW", YELLOW: "bloomY", SODIUM: "bloomY", COOL: "bloomW", RED: "bloomR", GREEN: "bloomG"}


def stars(w, h, n, seed, avoid=None):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        if avoid and avoid(x, y):
            continue
        r = rnd.choice([.4, .5, .6, .8])
        if rnd.random() < .5:
            d = rnd.uniform(3, 8)
            out.append(f'<circle class="tw" cx="{f1(x)}" cy="{f1(y)}" r="{r}" fill="#fff" style="animation-duration:{d:.1f}s;animation-delay:-{rnd.uniform(0, d):.1f}s"/>')
        else:
            out.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{r}" fill="#fff" opacity="{rnd.uniform(.15, .5):.2f}"/>')
    return "".join(out)


def city_galaxy(cx, cy, R, tilt, squash, seed, n_clusters, period, arms=2, wind=2.1):
    """A wide, loosely wound spiral whose 'stars' are clusters of city lights."""
    rnd = random.Random(seed)
    base, glow, flick, beacons = [], [], [], []
    # faint amber haze tracing the arms
    for a in range(arms):
        for i in range(40):
            t = i / 39
            th = t * wind * math.pi + a * 2 * math.pi / arms
            r = 20 + t * R
            glow.append(f'<circle cx="{f1(r * math.cos(th))}" cy="{f1(r * math.sin(th))}" r="{f1(22 + t * 40)}" fill="url(#haze)"/>')
    for _ in range(n_clusters):
        a = rnd.randrange(arms)
        t = rnd.random() ** 0.9
        th = t * wind * math.pi + a * 2 * math.pi / arms + rnd.gauss(0, .13)
        r = 16 + t * R + rnd.gauss(0, 7 + t * 24)
        x0, y0 = r * math.cos(th), r * math.sin(th)
        k = rnd.choice([1, 2, 3, 3, 4, 5, 6, 8])  # lights per block
        col = pick(rnd, t)
        for _ in range(k):
            x, y = x0 + rnd.gauss(0, 2.6), y0 + rnd.gauss(0, 2.6)
            c = col if rnd.random() < .7 else pick(rnd, t)
            sz = rnd.choice([.5, .6, .7, .8, .9, 1.1, 1.4])
            op = rnd.uniform(.45, 1) * (1 - .35 * t)
            if c == GREEN:
                op *= .55
            dot = f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{sz}" fill="{c}" opacity="{op:.2f}"/>'
            if c == RED and rnd.random() < .18:
                d = rnd.uniform(1.8, 3.2)
                beacons.append(f'<g class="bk" style="animation-duration:{d:.1f}s;animation-delay:-{rnd.uniform(0, d):.1f}s">'
                               f'<circle cx="{f1(x)}" cy="{f1(y)}" r="6" fill="url(#bloomR)"/><circle cx="{f1(x)}" cy="{f1(y)}" r="1.4" fill="{RED}"/></g>')
            elif rnd.random() < .06:
                d = rnd.uniform(3, 7)
                flick.append(f'<circle class="fl" cx="{f1(x)}" cy="{f1(y)}" r="{sz}" fill="{c}" style="animation-duration:{d:.1f}s;animation-delay:-{rnd.uniform(0, d):.1f}s"/>')
            else:
                base.append(dot)
            if sz >= 1.1 and rnd.random() < .35:
                glow.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(sz * 5)}" fill="url(#{BLOOM[c]})"/>')
    # faint sprawl between the arms
    for _ in range(n_clusters // 2):
        r = 30 + rnd.random() ** .7 * R * 1.05
        th = rnd.uniform(0, math.tau)
        c = pick(rnd, r / R)
        base.append(f'<circle cx="{f1(r * math.cos(th))}" cy="{f1(r * math.sin(th))}" r="{rnd.choice([.4, .5, .6])}" fill="{c}" opacity="{rnd.uniform(.12, .4):.2f}"/>')
    # dense downtown core
    for _ in range(n_clusters // 2):
        r = abs(rnd.gauss(0, 22))
        th = rnd.uniform(0, math.tau)
        c = rnd.choice([WARM, WARM, YELLOW, SODIUM, COOL])
        base.append(f'<circle cx="{f1(r * math.cos(th))}" cy="{f1(r * math.sin(th))}" r="{rnd.choice([.5, .7, .9])}" fill="{c}" opacity="{rnd.uniform(.5, 1):.2f}"/>')
    return (f'<g transform="translate({cx} {cy}) rotate({tilt}) scale(1 {squash})">'
            f'<g>{"".join(glow)}{"".join(base)}{"".join(flick)}{"".join(beacons)}'
            f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{period}s" repeatCount="indefinite"/></g>'
            f'<circle r="{R * .32:.0f}" fill="url(#core)"/></g>')


def header():
    W, H = 1200, 620
    name_d, nw = text_path(F_BLACK, "Aarit Poddar", 118, -3.2, space=16)
    sub_d, sw = text_path(F_MED, "JACK OF ALL TRADES, MASTER OF ALL TRADES", 15, 3.6)
    nx, ny = 64, 540
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Aarit Poddar — a wide spiral galaxy made of city lights">
{STYLE}
<defs>{DEFS}<clipPath id="fr"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>
<g clip-path="url(#fr)">
<rect width="{W}" height="{H}" fill="#000"/>
<rect width="{W}" height="{H}" fill="url(#glowGround)"/>
{stars(W, H, 170, 3, avoid=lambda x, y: y > 430 and x < 860)}
{city_galaxy(640, 240, 490, -10, .35, 17, 2100, 360, arms=2, wind=2.0)}
<path d="{name_d}" transform="translate({nx} {ny})" fill="#fff8ec"/>
<path d="{sub_d}" transform="translate({nx + 4} {ny + 40})" fill="{SODIUM}" opacity=".85"/>
</g>
</svg>'''
    open(os.path.join(OUT, "city-header.svg"), "w").write(svg)
    return nw


def footer():
    """A low city skyline of lights along the bottom edge, like the profile photo."""
    W, H = 1200, 200
    rnd = random.Random(41)
    dots, glow, flick = [], [], []
    for _ in range(900):
        x = rnd.uniform(0, W)
        depth = rnd.random() ** 1.6            # most lights near the horizon line
        y = H - 18 - depth * 70 * (0.6 + 0.4 * math.sin(x / 140) ** 2)
        c = pick(rnd, .5)
        sz = rnd.choice([.5, .6, .7, .9, 1.1, 1.4])
        op = rnd.uniform(.4, 1) * (1 - depth * .5)
        if c == GREEN:
            op *= .5
        if rnd.random() < .05:
            d = rnd.uniform(2.5, 6)
            flick.append(f'<circle class="fl" cx="{f1(x)}" cy="{f1(y)}" r="{sz}" fill="{c}" style="animation-duration:{d:.1f}s;animation-delay:-{rnd.uniform(0, d):.1f}s"/>')
        else:
            dots.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{sz}" fill="{c}" opacity="{op:.2f}"/>')
        if sz >= 1.1 and rnd.random() < .18:
            glow.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(sz * 4)}" fill="url(#{BLOOM[c]})"/>')
    beacons = []
    for x in (180, 520, 790, 1060):
        y = H - 70 - rnd.uniform(0, 30)
        d = rnd.uniform(2, 3)
        beacons.append(f'<g class="bk" style="animation-duration:{d:.1f}s"><circle cx="{x}" cy="{f1(y)}" r="7" fill="url(#bloomR)"/><circle cx="{x}" cy="{f1(y)}" r="1.5" fill="{RED}"/></g>')
    q, qw = text_path(F_MED, "explore. dream. discover.", 22, 1.0)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="city lights on the horizon — explore. dream. discover.">
{STYLE}
<defs>{DEFS}<clipPath id="fr"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>
<g clip-path="url(#fr)">
<rect width="{W}" height="{H}" fill="#000"/>
<rect width="{W}" height="{H}" fill="url(#glowGround)"/>
{stars(W, 110, 70, 12)}
{"".join(glow)}{"".join(dots)}{"".join(flick)}{"".join(beacons)}
<path d="{q}" transform="translate({(W - qw) / 2:.1f} 56)" fill="#fff8ec" opacity=".9"/>
</g>
</svg>'''
    open(os.path.join(OUT, "city-footer.svg"), "w").write(svg)


nw = header()
footer()
print("ok, name width", round(nw))
