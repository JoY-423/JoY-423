"""Shared SVG primitives. All art and animations must work in an img element."""
from base64 import b64encode
from html import escape
from json import loads
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
PROFILE = loads((ROOT / "profile.json").read_text(encoding="utf-8"))
GITHUB = f'https://github.com/{PROFILE["username"]}'
REPOSITORY = f'{GITHUB}/{PROFILE["username"]}'
TEAL, GOLD, PURPLE = "#2dd4bf", "#ffb84d", "#b48cff"
BLUE, MINT, ORANGE = "#8dbbff", "#72f2e2", "#ff9960"
INK, MUTED = "#f7f9ff", "#b6cbe4"
PHASE_COLORS = TEAL, GOLD, PURPLE


def xml(value):
    return escape(str(value), quote=True)


def label(x, y, value, size, color=INK, weight=600, mono=False, align="start"):
    family = ' class="mono"' if mono else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{align}"{family}>{xml(value)}</text>')


def rect(x, y, w, h, fill, radius=0, stroke="none", extra=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" {extra}/>')


def circle(x, y, r, fill, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'


def path(d, stroke, width=2, extra="", fill="none"):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def gradient(key, colors, end="1,1"):
    x, y = end.split(",")
    stops = "".join(f'<stop offset="{i / (len(colors) - 1):.3f}" stop-color="{color}"/>'
                    for i, color in enumerate(colors))
    return f'<linearGradient id="{key}" x2="{x}" y2="{y}">{stops}</linearGradient>'


def radial(key, color, opacity):
    return (f'<radialGradient id="{key}"><stop stop-color="{color}" stop-opacity="{opacity}"/>'
            '<stop offset="1" stop-color="#000000" stop-opacity="0"/></radialGradient>')


def grid(key, step, color, dotted=False):
    mark = circle(2, 2, 1.6, color) if dotted else path(f"M0 {step}V0H{step}", color, 1)
    return f'<pattern id="{key}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">{mark}</pattern>'


def panel(x, y, w, h, accent="#4473a2", fill="#0a203d", radius=24):
    return rect(x, y, w, h, fill, radius, accent, 'fill-opacity=".77" stroke-opacity=".68"')


def chip(x, y, w, h, name, color, size, fill="#101b24"):
    return (rect(x, y, w, h, fill, h / 2, color, 'stroke-opacity=".42"') +
            label(x + w / 2, y + h / 2 + size * .35, name, size, color, 700, True, "middle"))


def dash(d, color, width=3):
    return path(d, color, width, 'class="dash" stroke-dasharray="13 20" opacity=".62"')


def mover(d, duration, color, radius, delay=0):
    return (f'<circle class="motion-only" r="{radius}" fill="{color}" filter="url(#glow)">'
            f'<animateMotion dur="{duration}s" begin="{delay}s" repeatCount="indefinite" '
            f'path="{d}"/></circle>')


def animated_clip(key, x, y, height, width_values, times, duration, delay=0):
    values = ";".join(map(str, width_values))
    return (f'<clipPath id="{key}"><rect x="{x}" y="{y}" width="0" height="{height}">'
            f'<animate attributeName="width" values="{values}" keyTimes="{times}" '
            f'dur="{duration}s" begin="{delay}s" repeatCount="indefinite"/>'
            '</rect></clipPath>')


def marquee(x, y, w, h, names, accent, size, duration=23, fill="#0c2241", fade=True):
    groups = []
    offset = 0
    for name in names:
        chip_width = max(h * 2, len(name) * size * .62 + h*.75)
        groups.append(chip(offset, 0, chip_width, h - 4, name, accent, size, fill))
        offset += chip_width + h * .22
    width = round(offset, 2)
    repeats = int(w / width) + 2
    strip = "".join(f'<g transform="translate({i * width:.2f} 0)">{"".join(groups)}</g>'
                    for i in range(repeats))
    slide = (f'<animateTransform attributeName="transform" type="translate" '
             f'from="0 0" to="-{width} 0" dur="{duration}s" repeatCount="indefinite"/>')
    mask = ' mask="url(#tickerFade)"' if fade else ""
    defs = f'<clipPath id="tickerClip"><rect width="{w}" height="{h}"/></clipPath>'
    if fade:
        defs += ('<linearGradient id="tickerMask"><stop stop-color="black"/>'
                 '<stop offset=".07" stop-color="white"/><stop offset=".93" stop-color="white"/>'
                 '<stop offset="1" stop-color="black"/></linearGradient>'
                 f'<mask id="tickerFade" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
                 f'<rect width="{w}" height="{h}" fill="url(#tickerMask)"/></mask>')
    return (f'<defs>{defs}</defs><g transform="translate({x} {y})" '
            f'clip-path="url(#tickerClip)"{mask}><g class="motion-only">{strip}{slide}</g>'
            f'<g class="still">{"".join(groups[:3])}</g></g>')


COMMON_CSS = """
text { font-family: Inter, 'Segoe UI', system-ui, -apple-system, sans-serif; }
.mono { font-family: 'JetBrains Mono', 'SFMono-Regular', Consolas, monospace; }
.still { display:none; }
.pulse { animation: pulse var(--period,3s) ease-in-out var(--delay,0s) infinite alternate; }
.turn, .reverse { transform-box:fill-box; transform-origin:center; animation: rotate var(--period,36s) linear infinite; }
.reverse { animation-direction: reverse; }
.bob { animation: float var(--period,7s) ease-in-out var(--delay,0s) infinite; }
@keyframes pulse { from {opacity:.25} to {opacity:1} }
@keyframes rotate { to { transform:rotate(1turn) } }
@keyframes float { 0%,100% { transform:translateY(0) } 50% { transform:translateY(-9px) } }
.dash { animation: dash 4s linear infinite; }
@keyframes dash { to { stroke-dashoffset: -66; } }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
  .motion-only { display: none !important; }
  .still { display: inline !important; }
}
"""


def svg(width, height, title, description, defs, style, content):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">
  <title id="title">{xml(title)}</title>
  <desc id="desc">{xml(description)}</desc>
  <style><![CDATA[
{COMMON_CSS}
{style}
  ]]></style>
  <defs>
    <filter id="glow" x="-65%" y="-65%" width="230%" height="230%">
      <feGaussianBlur stdDeviation="6" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    {defs}
  </defs>
  {content}
</svg>
'''



def photo(name, x, y, w, h):
    content = b64encode((ROOT / "assets" / name).read_bytes()).decode("ascii")
    return (f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
            f'preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{content}"/>')


def wordmark(x, baseline, em, fill, gap=.08):
    """Use the pre-outlined, four-glyph logotype only for the matching name."""
    name = PROFILE["display_name"]
    art = loads((ROOT / "tools" / "wordmark.json").read_text(encoding="utf-8"))
    if art["name"] != name:
        units = sum(1 if ord(c) > 127 else .65 for c in name)
        return label(x, baseline, name, round(em * min(1, 4.3 / max(1, units))), fill, 850)
    letters = "".join(f'<path d="{d}" transform="translate({i*(1000+gap*1000):g} 0)"/>'
                      for i, d in enumerate(art["outlines"]))
    return (f'<g aria-label="{xml(name)}" transform="translate({x} {baseline}) '
            f'scale({em/1000:g} {-em/1000:g})" fill="{fill}">{letters}</g>')


def sparkle(x, y, size, color=INK, delay=0):
    return (f'<g transform="translate({x} {y}) scale({size/10:g})" fill="{color}">'
            f'<path class="pulse" style="--delay:-{delay}s;--period:1.8s" '
            'd="M0-14Q1-1 10 0Q1 1 0 14Q-1 1-10 0Q-1-1 0-14Z"/></g>')


def stars(w, h, n=36, seed=73):
    rng = Random(seed)
    points = []
    for i in range(n):
        x, y = rng.randrange(0, w), rng.randrange(0, h)
        z = round(rng.uniform(.45, 1.65) * w / 1300, 2)
        if i % 9 == 0:
            points.append(sparkle(x, y, z*3.2, "#c3e7ff", round(rng.random()*4, 2)))
        else:
            delay = round(rng.uniform(0, 6), 2)
            points.append(circle(x, y, z, "#c0eaff", f'class="pulse" style="--delay:-{delay}s"'))
    return "".join(points)


def meteor(x, y, size, seconds, delay):
    tail = f'<path d="M0 0L190 -3L360 0L190 3Z" fill="url(#tail)"/>' + circle(0, 0, 4, "#fff")
    return (f'<g class="motion-only" transform="translate({x} {y}) rotate(-25) scale({size})">'
            f'<g opacity="0"><animate attributeName="opacity" dur="{seconds}s" begin="-{delay}s" '
            f'values="0;.96;.92;0;0" keyTimes="0;.024;.07;.16;1" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" dur="{seconds}s" begin="-{delay}s" '
            'keyTimes="0;.16;1" values="0 0;-1060 0;-1060 0" repeatCount="indefinite"/>'
            + tail + '</g></g>')


TAIL = ('<linearGradient id="tail"><stop stop-color="#fff9d0"/><stop offset=".28" '
        'stop-color="#abdaff" stop-opacity=".44"/><stop offset="1" stop-color="#8dabff" stop-opacity="0"/></linearGradient>')
LEAF = ('<g id="maple"><path fill="url(#leaf)" d="M0-37L6-20L11-24L9-7L25-19L22-11L34-15L27-4L32-3L13 6'
        'L26 10L17 12L20 17L3 13L1 31L-2 31L-2 13L-22 18L-18 12L-28 10L-12 6L-32-4L-26-5L-34-16L-21-11'
        'L-25-19L-8-7L-11-24L-6-20Z"/>'
        '<path d="M0-30L0 12 M-25-10L0 8L25-10M-17 14L0 10L17 14" fill="none" stroke="#ffd074" stroke-width="1.3" opacity=".56"/></g>'
        + gradient("leaf", ("#ffca48", "#ff6a22", "#c53628")))


def drifting_leaf(course, size, period, phase):
    return (f'<g class="motion-only"><animateMotion path="{course}" dur="{period}s" begin="-{phase}s" repeatCount="indefinite"/>'
            f'<g transform="scale({size})"><g><animateTransform attributeName="transform" type="rotate" '
            f'values="-30;35;155;210;330" dur="{period/1.75:.2f}s" repeatCount="indefinite"/>'
            '<use href="#maple"/></g></g></g>')


def canvas(width, height, content, radius=32):
    return (f'<defs><clipPath id="sheet">{rect(0, 0, width, height, "#fff", radius)}</clipPath></defs>'
            f'<g clip-path="url(#sheet)">{content}</g>'
            + rect(1, 1, width-2, height-2, "none", radius, "#77b4eb", 'stroke-width="2" stroke-opacity=".32"'))


def space(w, h, tint="#172b58"):
    defs = gradient("sky", ("#071427", tint, "#09182f")) + radial("halo", "#1366bf", .36)
    body = (rect(0, 0, w, h, "url(#sky)") + circle(w*.83, -h*.01, w*.5, "url(#halo)") +
            stars(w, h, max(34, round(w*.029))))
    return defs, body


def icon(kind, x, y, scale, color, delay=0):
    shapes = [
        'M-25-12H-15L-10-19H10L15-12H25V18H-25Z M11 2A11 11 0 1 1-11 2A11 11 0 1 1 11 2M17-6h2',
        'M0 25Q-20 6-20-6A20 20 0 0 1 20-6Q20 6 0 25Z M7-6A7 7 0 1 1-7-6A7 7 0 1 1 7-6',
        'M-12 16H9A8 8 0 1 0 9 0H-9A8 8 0 1 1-9-16H19M10-24L19-16L10-8M-12 16A6 6 0 1 1-24 16A6 6 0 1 1-12 16',
        'M-16-9V-19H-6 M6-19H16V-9 M16 9V19H6 M-6 19H-16V9 M-5 0H5 M0-5V5',
        'M-24 21H24M-15 21L-7 5H7L15 21M-5 5L-18-11L-10-19L8-8M8-8L14-17L24-13M8-8L13 2L23 0M-12-14h1',
        'M-16-16H16V16H-16Z M-7-7H7V7H-7Z M-8-16V-24M8-16V-24M-8 16V24M8 16V24M-16-8H-24M-16 8H-24M16-8H24M16 8H24'
    ]
    return (f'<g transform="translate({x} {y}) scale({scale})"><g class="symbol" style="--beat:-{delay}s">'
            + path(shapes[kind], color, 3.3, 'stroke-linecap="round" stroke-linejoin="round"') + '</g></g>')


SYMBOLS = """
.symbol { transform-box:fill-box; transform-origin:center; animation:breathe 5.4s ease-in-out var(--beat) infinite }
@keyframes breathe { 0%,45%,100% {transform:scale(1)} 17% {transform:scale(1.12)} }
"""
