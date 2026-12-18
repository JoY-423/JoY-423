"""The observatory, personal introduction and animated navigation stack."""
from drawing import (
    BLUE, INK, LEAF, MINT, MUTED, ORANGE, PROFILE, SYMBOLS, TAIL,
    canvas, circle, dash, drifting_leaf, gradient, grid, icon, label, marquee,
    meteor, mover, path, photo, radial, rect, space, sparkle, stars, svg,
    wordmark,
)


def header():
    w, h = 3840, 1280
    defs = (LEAF + TAIL +
            '<linearGradient id="veil"><stop stop-color="#03112c" stop-opacity=".72"/>'
            '<stop offset=".37" stop-color="#061638" stop-opacity=".49"/>'
            '<stop offset=".59" stop-color="#082040" stop-opacity="0"/></linearGradient>' +
            gradient("porcelain", ("#fffdf6", "#e3f3ff"), "0,1") +
            gradient("line", (ORANGE, "#ffd399", MINT), "1,0") +
            grid("matrix", 112, "#5395b9", True) +
            '<linearGradient id="scan"><stop stop-color="#b3ffff" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="#b3ffff" stop-opacity=".8"/>'
            '<stop offset="1" stop-color="#b3ffff" stop-opacity="0"/></linearGradient>')
    body = (photo("dusk.jpg", 0, 0, w, h) + rect(0, 0, w, h, "url(#veil)") +
            rect(0, 0, 1480, h, "url(#matrix)", extra='opacity=".22"') +
            stars(2520, 715, 42) + meteor(2160, 40, 1, 11, 2) + meteor(2550, 184, .47, 14, 8) +
            drifting_leaf("M2990-120C2910 240 2190 450 2390 706S1790 1100 1850 1450", 1.08, 17, 3) +
            drifting_leaf("M3920 220Q3520 760 3250 820T2930 1430", .72, 12, 6) +
            drifting_leaf("M2120-160C1820 440 2080 684 1770 825S1460 1110 1270 1440", .58, 20, 12))
    # A sparse moving asterism and a low-contrast scan, leaving the eyes clear.
    trail = "M1480 228L1670 119L1816 205L2020 114L2160 132"
    body += path(trail, "#9ad6ff", 3, 'opacity=".32"') + mover(trail, 6.5, INK, 6, -2.5)
    for i, (x, y) in enumerate(((1480, 228), (1670, 119), (1816, 205), (2020, 114), (2160, 132))):
        body += circle(x, y, 6, "#def7ff") + sparkle(x, y, 15, INK, i*.6)
    body += (path("M2750 293v-90h90M3510 203h90v90M2750 665v90h90M3510 755h90v-90",
                  "#adf8fa", 3, 'stroke-linecap="round" opacity=".51"') +
             '<g class="motion-only"><rect x="2690" y="215" width="950" height="4" fill="url(#scan)">'
             '<animate attributeName="y" dur="8s" values="215;755;215" repeatCount="indefinite"/>'
             '<animate attributeName="opacity" values=".15;.67;.15" dur="4s" repeatCount="indefinite"/></rect></g>' +
             sparkle(3082, 501, 14, "#9ffff8", 1.1))
    body += ('<use href="#maple" transform="translate(263 209) rotate(20) scale(1.42)"/>' +
             label(347, 233, "@"+PROFILE["username"], 77, "#c8e3fb", 600, True) +
             wordmark(202, 618, 338, "url(#porcelain)", .1) +
             label(218, 811, PROFILE["headline"], 111, INK, 720) +
             rect(222, 884, 246, 7, "url(#line)", 3) +
             path("M483 888H1596", "#a6d4f7", 2, 'opacity=".36"') +
             marquee(177, 973, 1536, 136, PROFILE["keywords"], "#d3f4ff", 60, 27, "#0b2546") +
             '<g class="motion-only"><rect y="1268" width="1190" height="9" fill="url(#scan)">'
             '<animate attributeName="x" from="-1200" to="3840" dur="9s" repeatCount="indefinite"/></rect></g>')
    return svg(w, h, PROFILE["display_name"]+" · "+PROFILE["headline"],
               "A maple-marked robot watches the stars above a mountain observatory. " +
               ", ".join(PROFILE["keywords"])+".", defs, "", canvas(w, h, body, 76))


def profile_card():
    defs, body = space(1600, 680, "#112e55")
    defs += (LEAF + gradient("edge", (MINT, BLUE, "#eab8ff", ORANGE)) +
             '<clipPath id="portrait"><circle cx="1268" cy="309" r="208"/></clipPath>'
             '<linearGradient id="polish" gradientUnits="userSpaceOnUse" x1="-370" x2="0">'
             '<stop stop-color="#f4f3eb"/><stop offset=".45" stop-color="#fff"/>'
             '<stop offset=".55" stop-color="#80f8f3"/><stop offset="1" stop-color="#f4f3eb"/>'
             '<animateTransform attributeName="gradientTransform" type="translate" dur="7s" '
             'values="0;1160;1160" keyTimes="0;.5;1" repeatCount="indefinite"/></linearGradient>')
    style = """
.skill { opacity:0; animation:skill 16s ease-in var(--offset) infinite }
@keyframes skill { 0%,11.35%{opacity:1} 13.5%,98.6%{opacity:0} 100%{opacity:1} }
"""
    # The large low-contrast ellipses echo the instrument rings in the diagram.
    body += circle(1290, 302, 530, "#285398", 'opacity=".09"')
    for r in (335, 389, 460, 534):
        body += circle(1268, 309, r, "none", 'stroke="#98befd" stroke-opacity=".16" stroke-width="1.7"')
    route = "M821 35L936 207L900 374L981 461L1074 622"
    body += path(route, BLUE, 1.7, 'opacity=".32"') + mover(route, 7, MINT, 4, -5)
    for x, y in ((936, 207), (900, 374), (981, 461), (1074, 622)):
        body += circle(x, y, 5, "#84a8d1")
    body += ('<use href="#maple" transform="translate(89 83) rotate(17) scale(.62)"/>' +
             label(133, 95, "ABOUT ME", 29, "#c9e2fb", 750, True) +
             '<g class="motion-only">' + wordmark(63, 249, 124, "url(#polish)") + '</g>' +
             '<g class="still">' + wordmark(63, 249, 124, INK) + '</g>' +
             label(67, 334, PROFILE["role"], 42, INK, 650) +
             label(68, 412, "Exploring", 38, MUTED, 480))
    skills = PROFILE["keywords"]
    for i, name in enumerate(skills):
        body += (f'<g class="skill motion-only" style="--offset:{(i-len(skills))*16/len(skills):.4f}s">' +
                 label(263, 412, name, 40, MINT, 740) + '</g>')
    body += '<g class="still">' + label(263, 412, skills[0], 40, MINT, 740) + '</g>'
    body += path("M70 473H874", "#41658d", 1.5)
    count = PROFILE["stats"]["public_project_count"]
    metrics = [[str(count), "Public project" if count == 1 else "Public projects"], *PROFILE["highlights"]]
    for i, (x, (value, title)) in enumerate(zip((68, 349, 595), metrics)):
        body += label(x, 555, value, 43, (ORANGE, MINT, BLUE)[i], 740)
        body += label(x, 609, title, 28, MUTED, 500)
    for x in (308, 554):
        body += path(f"M{x} 524v86", "#41658d", 2)
    body += (circle(1268, 309, 219, "#081a35", 'stroke="url(#edge)" stroke-width="6"') +
             '<g clip-path="url(#portrait)">' + photo("avatar.jpg", 1060, 101, 416, 416) + '</g>' +
             circle(1268, 309, 244, "none", 'class="turn" stroke="#93e8ff" opacity=".8" stroke-dasharray="190 31 12 32 4 310" stroke-width="3"') +
             circle(1268, 309, 258, "none", 'class="reverse" stroke="#a5bfe1" opacity=".6" stroke-dasharray="2 13" stroke-width="6"') +
             sparkle(1459, 162, 21, "#ffe4c2") +
             label(1268, 622, "@"+PROFILE["username"], 31, "#cfe2ff", 640, True, "middle"))
    return svg(1600, 680, PROFILE["display_name"], PROFILE["role"]+". "+PROFILE["engineering"],
               defs, style, canvas(1600, 680, body))



def specialization():
    w, h = 3840, 2160
    defs, body = space(w, h, "#10294c")
    defs += (grid("dots", 84, "#4873a0", True) + radial("radar", "#1da1c8", .25) +
             gradient("signal", (MINT, "#66d6ff", "#9bafff", "#ffbc80"), "1,0") +
             gradient("card", ("#112c4d", "#0a1d38")))
    body += rect(0, 0, w, h, "url(#dots)", extra='opacity=".6"')
    cx, cy = 1920, 1152
    body += (circle(cx, cy, 1050, "url(#radar)") +
             circle(cx, cy, 770, "none", 'stroke="#6ac6e9" stroke-width="3" opacity=".24"') +
             circle(cx, cy, 809, "none", 'stroke="#72c9fc" stroke-width="12" stroke-dasharray="3 38" opacity=".46" class="turn" style="--period:85s"') +
             circle(cx, cy, 852, "none", 'stroke="url(#signal)" stroke-width="5" stroke-dasharray="512 450 127 77 48 190" opacity=".59" class="reverse" style="--period:55s"'))
    body += (label(142, 188, PROFILE["tagline"], 136, INK, 760) +
             label(3690, 162, "ROBOTICS   /   AUTONOMY", 52, MINT, 640, True, "end") +
             path("M148 274H3692", "#305078", 3))
    colors = [MINT, "#80dfff", "#9ebcff", "#d4b0ff", "#ffb873"]
    cols = [1280, 1600, 1920, 2240, 2560]
    layers = [[(x, cy+(j-(n-1)/2)*148) for j in range(n)] for x, n in zip(cols, (5, 7, 8, 7, 3))]
    for i, (here, there) in enumerate(zip(layers, layers[1:])):
        for j, (x1, y1) in enumerate(here):
            for k, (x2, y2) in enumerate(there):
                if abs(j/(len(here)-1) - k/(len(there)-1)) > .48:
                    continue
                track = f"M{x1} {y1:g}C{x1+150} {y1:g} {x2-150} {y2:g} {x2} {y2:g}"
                body += path(track, colors[i], 3.5, 'opacity=".34"')
                if k == round(j*(len(there)-1)/(len(here)-1)):
                    body += path(track, colors[i], 4, 'class="dash" stroke-dasharray="11 22" opacity=".64"')
                    body += mover(track, 2.7+i*.15, "#edffff", 10, round(-j*.46-i*1.3, 2))
    for i, layer in enumerate(layers):
        for j, (x, y) in enumerate(layer):
            color = colors[i]
            body += (circle(x, y, 32, "#102a48", f'stroke="{color}" stroke-width="5"') +
                     circle(x, y, 17, color, f'class="pulse" style="--delay:-{i+.4*j:.1f}s"'))
    for i, name in enumerate(("INPUT", "FUSION", "STATE", "PLAN", "ACTION")):
        x = cols[i]
        body += label(x, 2070, name, 54, colors[i], 720, True, "middle")
        if i < 4:
            body += path(f"M{x+119} 2050h82m-21-16 21 16-21 16", "#91aed0", 5)
    for i, domain in enumerate(PROFILE["domains"]):
        right = i >= 3
        x = 2825 if right else 105
        y = 391 + (i % 3) * 550
        color = (MINT, "#80dfff", "#91bfff", "#acbaff", "#d9b4ff", "#ffbd7f")[i]
        a, b = (2560, x) if right else (x+910, 1280)
        start_y, end_y = (layers[-1][i-3][1], y+215) if right else (y+215, layers[0][i*2][1])
        route = f"M{a} {start_y:g} C{a+155} {start_y:g} {b-155} {end_y:g} {b} {end_y:g}"
        body += path(route, color, 4.5, 'opacity=".4"') + dash(route, color, 5) + mover(route, 3.4, color, 12, -.55*i)
        body += (rect(x, y, 910, 430, "url(#card)", 46, "#3a6189", 'stroke-width="3"') +
                 circle(x+96, y+102, 61, color, 'opacity=".12"') +
                 icon(i, x+96, y+102, 1.49, color, i*.9) +
                 label(x+194, y+127, domain["title"], 71, color, 710))
        for j, line in enumerate(domain["detail"]):
            dy = y+220+j*75
            body += circle(x+94, dy-16, 7, color) + label(x+147, dy, line, 53, "#d5e3f4", 470)
    return svg(w, h, PROFILE["tagline"],
               "Conceptual navigation pipeline, from sensory input through fusion, state estimation and planning to action. " +
               ", ".join(d["title"] for d in PROFILE["domains"])+".", defs, SYMBOLS, canvas(w, h, body, 76))



def robolab():
    # The arm is the real AXIAL workbench viewport. Only the orbital marks and tracer move.
    w, h = 1242, 460
    defs, body = space(w, h)
    defs += ('<clipPath id="studio"><rect x="247" y="0" width="738" height="460"/></clipPath>'
             '<linearGradient id="edges"><stop stop-color="#081729"/>'
             '<stop offset=".20" stop-color="#081729"/><stop offset=".335" stop-color="#081729" stop-opacity="0"/>'
             '<stop offset=".665" stop-color="#081729" stop-opacity="0"/><stop offset=".792" stop-color="#081729"/>'
             '<stop offset="1" stop-color="#081729"/></linearGradient>')
    body += ('<g clip-path="url(#studio)">' + photo("axial.jpg", -30, -184, 1312, 820) + '</g>' +
             rect(0, 0, w, h, "url(#edges)") + stars(380, 460, 21) +
             '<g transform="translate(892 0)">' + stars(335, 460, 22, 24) + '</g>')
    trace = "M659 155L745 108L828 156L826 251L743 300L660 251Z"
    body += (mover(trace, 6, "#ffde97", 6, -1.6) +
             path("M64 78V47h47M1131 47h47V78M64 380v31h47M1131 411h47v-31", "#5582aa", 3) +
             label(86, 158, "AXIAL", 43, MINT, 640, True) +
             label(78, 269, "6R", 114, INK, 780) +
             path("M88 313H273", "#527897", 3) +
             path("M88 313H157", ORANGE, 5) +
             label(86, 357, "SERIAL ARM", 25, MUTED, 620, True))
    for i, r in enumerate((65, 101, 128)):
        body += circle(1035, 232, r, "none", f'stroke="#5f9ccd" stroke-width="{2+i}" '
                       f'class="{"turn" if i % 2 else "reverse"}" stroke-dasharray="{15+i*11} {11+i*7}" opacity=".55"')
    body += (path("M1035 177l48 27v55l-48 28-48-28v-55Z", MINT, 3, 'opacity=".76"') +
             icon(4, 1035, 232, 1.15, "#e4fbff"))
    return svg(w, h, "RoboLab 2.0 · AXIAL 6R", "A six-axis arm traces a hexagon inside the 3D simulator.",
               defs, SYMBOLS, canvas(w, h, body, 32))
