"""Generates the dreamy spiral-galaxy header and footer for the spruceworld profile.
Usage: python3 galaxy.py <font_dir> <out_dir>"""
import math, random, sys, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT_DIR, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
F_ITAL = TTFont(os.path.join(FONT_DIR, "cormorant-garamond-latin-300-italic.woff2"))
F_REG = TTFont(os.path.join(FONT_DIR, "cormorant-garamond-latin-400-normal.woff2"))

# soft, dreamy palette
INK = "#06050f"
LAV, ROSE, BLUE, PEACH, CREAM = "#c9b8ff", "#f2b8d0", "#a9c9ff", "#ffd9c2", "#fff6ea"


def text_path(font, text, size, tracking=0.0):
    """Returns (svg path d, width) for text set at the given size, baseline at y=0."""
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    upm = font["head"].unitsPerEm
    s = size / upm
    pen = SVGPathPen(gs)
    x = 0.0
    for ch in text:
        name = cmap.get(ord(ch))
        if name is None:
            continue
        tp = TransformPen(pen, (s, 0, 0, -s, x, 0))
        gs[name].draw(tp)
        x += gs[name].width * s + tracking
    return pen.getCommands(), x - tracking


def fmt(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def starfield(w, h, n, seed, twinkle_ratio=0.6, exclude=None):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        if exclude and exclude(x, y):
            continue
        r = rnd.choice([0.4, 0.5, 0.6, 0.7, 0.8, 1.0, 1.2])
        col = rnd.choice([CREAM, CREAM, CREAM, LAV, BLUE, ROSE])
        if rnd.random() < twinkle_ratio:
            d = rnd.uniform(2.5, 7)
            out.append(f'<circle class="tw" cx="{fmt(x)}" cy="{fmt(y)}" r="{r}" fill="{col}" '
                       f'style="animation-duration:{d:.1f}s;animation-delay:-{rnd.uniform(0, d):.1f}s"/>')
        else:
            out.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{r}" fill="{col}" opacity="{rnd.uniform(.25, .7):.2f}"/>')
    return "".join(out)


def sparkles(points, seed):
    rnd = random.Random(seed)
    out = []
    for x, y, s in points:
        d = rnd.uniform(4, 8)
        out.append(
            f'<g class="sp" transform="translate({x} {y})" style="animation-duration:{d:.1f}s;animation-delay:-{rnd.uniform(0, d):.1f}s">'
            f'<path d="M0 {-s}Q0.6 -0.6 {s} 0Q0.6 0.6 0 {s}Q-0.6 0.6 {-s} 0Q-0.6 -0.6 0 {-s}Z" fill="{CREAM}"/>'
            f'<circle r="{s * 0.9:.1f}" fill="url(#starGlow)"/></g>')
    return "".join(out)


STYLE = """
<style>
.tw{animation:tw 4s ease-in-out infinite}
.sp{animation:sp 6s ease-in-out infinite}
.breathe{animation:br 14s ease-in-out infinite}
.title{animation:rise 3.2s cubic-bezier(.2,.7,.2,1) both}
.sub{animation:rise 3.2s cubic-bezier(.2,.7,.2,1) .9s both}
@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}
@keyframes sp{0%,100%{opacity:.25;transform-box:fill-box}50%{opacity:1}}
@keyframes br{0%,100%{opacity:.55}50%{opacity:.9}}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.tw,.sp,.breathe,.title,.sub{animation:none}}
</style>"""


def galaxy(cx, cy, radius, tilt, squash, seed, count, period):
    rnd = random.Random(seed)
    parts = []
    # soft haze along the arms (radial-gradient blobs, no filters → cheap to animate)
    for arm in range(2):
        for i in range(48):
            t = i / 47
            th = t * 3.0 * math.pi + arm * math.pi
            r = 14 + t * radius * 0.92
            x, y = r * math.cos(th), r * math.sin(th)
            g = "hazeL" if (i + arm) % 3 else "hazeR"
            parts.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(18 + t * 30)}" fill="url(#{g})" opacity="{0.9 - t * 0.45:.2f}"/>')
    # stars in the arms
    for _ in range(count):
        arm = rnd.randrange(2)
        t = rnd.random() ** 0.85
        th = t * 3.0 * math.pi + arm * math.pi + rnd.gauss(0, 0.07)
        r = 12 + t * radius + rnd.gauss(0, 3 + t * 9)
        x, y = r * math.cos(th), r * math.sin(th)
        if t < 0.18:
            col = rnd.choice([CREAM, PEACH])
        elif t < 0.55:
            col = rnd.choice([CREAM, LAV, LAV, ROSE])
        else:
            col = rnd.choice([BLUE, LAV, CREAM, BLUE])
        sz = rnd.choice([0.5, 0.6, 0.7, 0.8, 1.0, 1.0, 1.3, 1.7])
        parts.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{sz}" fill="{col}" opacity="{rnd.uniform(.35, 1):.2f}"/>')
    # diffuse disk + bulge
    for _ in range(count // 6):
        r = abs(rnd.gauss(0, radius * 0.45))
        th = rnd.uniform(0, math.tau)
        parts.append(f'<circle cx="{fmt(r * math.cos(th))}" cy="{fmt(r * math.sin(th))}" r="{rnd.choice([0.4, 0.5, 0.7])}" fill="{CREAM}" opacity="{rnd.uniform(.15, .55):.2f}"/>')
    for _ in range(count // 5):
        r = abs(rnd.gauss(0, 18))
        th = rnd.uniform(0, math.tau)
        parts.append(f'<circle cx="{fmt(r * math.cos(th))}" cy="{fmt(r * math.sin(th))}" r="{rnd.choice([0.6, 0.8, 1.0])}" fill="{PEACH}" opacity="{rnd.uniform(.4, .9):.2f}"/>')
    return (f'<g transform="translate({cx} {cy}) rotate({tilt}) scale(1 {squash})">'
            f'<circle r="{radius * 1.15:.0f}" fill="url(#disk)"/>'
            f'<g>{"".join(parts)}'
            f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{period}s" repeatCount="indefinite"/></g>'
            f'<circle r="{radius * 0.3:.0f}" fill="url(#core)" class="breathe"/>'
            f'</g>')


DEFS = f"""
<radialGradient id="sky" cx="50%" cy="42%" r="80%"><stop offset="0" stop-color="#1a1433"/><stop offset=".45" stop-color="#0d0a1f"/><stop offset="1" stop-color="{INK}"/></radialGradient>
<radialGradient id="nebR"><stop offset="0" stop-color="{ROSE}" stop-opacity=".22"/><stop offset="1" stop-color="{ROSE}" stop-opacity="0"/></radialGradient>
<radialGradient id="nebL"><stop offset="0" stop-color="{LAV}" stop-opacity=".2"/><stop offset="1" stop-color="{LAV}" stop-opacity="0"/></radialGradient>
<radialGradient id="nebB"><stop offset="0" stop-color="{BLUE}" stop-opacity=".16"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<radialGradient id="hazeL"><stop offset="0" stop-color="{LAV}" stop-opacity=".22"/><stop offset="1" stop-color="{LAV}" stop-opacity="0"/></radialGradient>
<radialGradient id="hazeR"><stop offset="0" stop-color="{ROSE}" stop-opacity=".18"/><stop offset="1" stop-color="{ROSE}" stop-opacity="0"/></radialGradient>
<radialGradient id="disk"><stop offset="0" stop-color="{LAV}" stop-opacity=".18"/><stop offset=".6" stop-color="{LAV}" stop-opacity=".05"/><stop offset="1" stop-color="{LAV}" stop-opacity="0"/></radialGradient>
<radialGradient id="core"><stop offset="0" stop-color="#fffaf2" stop-opacity=".95"/><stop offset=".25" stop-color="{PEACH}" stop-opacity=".55"/><stop offset="1" stop-color="{ROSE}" stop-opacity="0"/></radialGradient>
<radialGradient id="starGlow"><stop offset="0" stop-color="{CREAM}" stop-opacity=".5"/><stop offset="1" stop-color="{CREAM}" stop-opacity="0"/></radialGradient>
<linearGradient id="ink" x1="0" x2="1"><stop offset="0" stop-color="{LAV}"/><stop offset=".5" stop-color="{CREAM}"/><stop offset="1" stop-color="{ROSE}"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-.35 0;.35 0;-.35 0" dur="16s" repeatCount="indefinite"/></linearGradient>
<filter id="soft" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="6" result="b"/><feColorMatrix in="b" type="matrix" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 .55 0"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
"""


def header():
    W, H = 1200, 560
    gx, gy = 600, 222
    title_d, tw = text_path(F_ITAL, "spruce world", 104, 1.5)
    sub_d, sw = text_path(F_REG, "explore  ·  dream  ·  discover", 19, 4.2)
    tx, ty = (W - tw) / 2, 470
    sx, sy = (W - sw) / 2, 516
    shooting = (f'<g opacity="0"><line x1="0" y1="0" x2="-90" y2="-26" stroke="url(#trail)" stroke-width="1.2" stroke-linecap="round"/>'
                f'<animateTransform attributeName="transform" type="translate" values="880 70;1100 134" dur="1.6s" begin="5s;ss.end+17s" id="ss"/>'
                f'<animate attributeName="opacity" values="0;.9;0" dur="1.6s" begin="5s;ss.end+17s"/></g>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="spruce world: a slowly turning spiral galaxy among twinkling stars">
{STYLE}
<defs>{DEFS}
<linearGradient id="trail" x1="1" x2="0"><stop offset="0" stop-color="{CREAM}"/><stop offset="1" stop-color="{CREAM}" stop-opacity="0"/></linearGradient>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<g class="breathe">
<ellipse cx="250" cy="170" rx="330" ry="210" fill="url(#nebL)"/>
<ellipse cx="960" cy="330" rx="360" ry="220" fill="url(#nebR)"/>
<ellipse cx="640" cy="80" rx="420" ry="160" fill="url(#nebB)"/>
</g>
{starfield(W, H, 260, 9)}
{sparkles([(132, 96, 7), (1064, 70, 6), (930, 452, 5), (214, 420, 5), (1128, 240, 4), (72, 268, 4)], 4)}
{shooting}
{galaxy(gx, gy, 270, -16, 0.56, 23, 2400, 300)}
<g class="title"><path d="{title_d}" transform="translate({tx:.1f} {ty})" fill="url(#ink)" filter="url(#soft)"/></g>
<g class="sub"><path d="{sub_d}" transform="translate({sx:.1f} {sy})" fill="{LAV}" opacity=".75"/></g>
</g>
</svg>'''
    with open(os.path.join(OUT, "galaxy-header.svg"), "w") as f:
        f.write(svg)


def footer():
    W, H = 1200, 220
    q1, w1 = text_path(F_ITAL, "throw off the bowlines. sail away from the safe harbor.", 38, 0.8)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="throw off the bowlines. sail away from the safe harbor.">
{STYLE}
<defs>{DEFS}<clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath></defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<g class="breathe"><ellipse cx="300" cy="200" rx="380" ry="120" fill="url(#nebR)"/><ellipse cx="900" cy="30" rx="380" ry="120" fill="url(#nebL)"/></g>
{starfield(W, H, 120, 31)}
{sparkles([(1080, 60, 5), (150, 50, 4), (980, 176, 4)], 8)}
{galaxy(1050, 150, 46, 25, 0.4, 5, 260, 160)}
<g class="title"><path d="{q1}" transform="translate({(W - w1) / 2:.1f} 124)" fill="url(#ink)" filter="url(#soft)"/></g>
</g>
</svg>'''
    with open(os.path.join(OUT, "galaxy-footer.svg"), "w") as f:
        f.write(svg)


header()
footer()
print("ok")
