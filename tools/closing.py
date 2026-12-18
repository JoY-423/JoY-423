"""Hardware milestone, a visual feedback walkthrough and the night landscape."""
from math import cos, pi, sin
from drawing import (
    BLUE, GOLD, INK, LEAF, MINT, MUTED, PROFILE, SYMBOLS, TAIL,
    animated_clip, canvas, circle, gradient, grid, icon, label, marquee,
    meteor, mover, panel, path, photo, radial, rect, space, sparkle, stars, svg,
)


def star_polygon(radius):
    points = []
    for i in range(10):
        angle = (i*.2-.5)*pi
        r = radius*(.47 if i % 2 else 1)
        points.append(f"{r*cos(angle):.2f},{r*sin(angle):.2f}")
    return "M" + " L".join(points) + "Z"


def achievements():
    defs, body = space(1920, 600, "#24204b")
    defs += (LEAF + gradient("metal", ("#fff0b0", "#ec8f37", "#fff0ad", "#ffc464")) +
             gradient("ink", ("#132748", "#231743")) + grid("copper", 64, "#52447e") +
             radial("light", "#ff9854", .31) +
             '<linearGradient id="goldtype" x2="1" y2="0"><stop stop-color="#fff4d6"/>'
             '<stop offset=".24" stop-color="#ffb777"><animate attributeName="offset" values=".1;.94;.1" '
             'dur="8s" repeatCount="indefinite"/></stop><stop offset="1" stop-color="#fff7d6"/></linearGradient>')
    style = """
.board { animation:drift 14s linear infinite }
@keyframes drift { to { transform:translate(64px,64px) } }
"""
    body += (rect(-128, -128, 2190, 870, "url(#copper)", extra='class="board" opacity=".34"') +
             circle(262, 277, 408, "url(#light)"))
    # Signal paths branch from the medal. Staggered pulses travel along the tracks.
    for i in range(5):
        a, b = 180+i*49, 24+i*34
        body += path(f"M-20 {a}H57L153 {a+96}", "#d99b51", 4, 'opacity=".38"')
        track = f"M1950 {b}H{1870-i*28}l-88 88H{1670-i*36}"
        body += path(track, "#dc9e58", 4, 'opacity=".42"')
        body += circle(1670-i*36, b+88, 10, "#172241", 'stroke="#e0ad76" stroke-width="4" opacity=".72"')
        body += mover(track, 5+i*.27, "#ffe4aa", 5, -i*1.1)
    body += (path("M160 303H291L247 506L186 455L116 484Z", "#dfae60", 5, fill="#b14545") +
             path("M256 303H387L432 484L359 455L304 506Z", "#ffdc7d", 5, fill="#d35b43") +
             circle(273, 252, 178, "url(#metal)") + circle(273, 252, 159, "url(#ink)") +
             circle(273, 252, 145, "none", 'stroke="url(#metal)" stroke-width="14" stroke-dasharray="5 17.2" class="turn"') +
             circle(273, 252, 128, "none", 'stroke="#ffe3a2" stroke-width="2" opacity=".58"') +
             '<g transform="translate(273 256) rotate(8) scale(2.84)"><use href="#maple"/></g>' +
             sparkle(412, 148, 29, "#fffce2") + sparkle(124, 338, 18, "#fece6f", 1.1))
    story = PROFILE["milestones"]
    body += (label(537, 145, "OPEN SOURCE   /   ROBOTICS", 39, "#f2d7b4", 650, True) +
             '<g class="motion-only">' + label(530, 286, story["headline"], 103, "url(#goldtype)", 760) + '</g>' +
             '<g class="still">' + label(530, 286, story["headline"], 103, "#ffdf9e", 760) + '</g>' +
             label(536, 376, story["subtitle"], 44, "#e2e2fd", 490) +
             marquee(499, 445, 1344, 92, story["ticker"], "#ffdda6", 35, 25, "#1c2143"))
    return svg(1920, 600, "Open source milestone", story["headline"] + ". " + story["subtitle"],
               defs, style, canvas(1920, 600, body, 44))


def feedback():
    defs, body = space(1600, 860, "#152c52")
    defs += (gradient("gold", ("#fff3aa", "#ffb44c", "#ff8e56")) + gradient("send", ("#75ecd1", "#8bd9f8"), "1,0") +
             radial("glowStar", "#d78f39", .27) + TAIL +
             f'<path id="star" d="{star_polygon(52)}" stroke-linejoin="round" stroke-width="5"/>')
    style = """
.star {transform-origin:center;transform-box:fill-box;opacity:0;animation:var(--select) 14s ease-out infinite;}
.focus {animation:focus 14s var(--start) infinite;opacity:0}
.rating {animation:show 14s infinite}
.mouse {animation:pointer 14s infinite}
.button {transform-origin:center;transform-box:fill-box;animation:hit 14s ease-in-out infinite}
.confirm {animation:done 14s infinite}
.pending {animation:send 14s infinite}
.ripple {opacity:0;animation:ripple 14s ease-out infinite;transform-origin:center;transform-box:fill-box}

@keyframes focus {0%,26%,100%{opacity:0} 2%,22%{opacity:1}}
@keyframes show {0%,20%,93%,100%{opacity:0} 25%,89%{opacity:1}}
@keyframes pointer {0%,56%,89%,100%{opacity:0} 60%,85%{opacity:1}}
@keyframes hit {0%,71%,77%,100%{transform:scale(1)} 73.4%{transform:scale(.95)}}
@keyframes done {0%,74%,95%,100%{opacity:0} 76%,93%{opacity:1}}
@keyframes send {0%,73%,97%,100%{opacity:1} 75%,95%{opacity:0}}
@keyframes ripple {0%,72%{opacity:0;transform:scale(.1)} 73%{opacity:.8} 84%,100%{opacity:0;transform:scale(3.6)}}
"""
    body += (circle(340, 415, 400, "url(#glowStar)") + meteor(555, -9, .43, 12, 2.3) +
             label(80, 122, "PROFILE FEEDBACK", 30, "#95e9ed", 630, True) +
             label(76, 262, "How was", 84, INK, 720) +
             label(76, 354, "your visit?", 84, INK, 720) +
             sparkle(545, 209, 18, "#ffce75") + sparkle(607, 275, 10, "#ffe4af", 1.1))
    for i in range(5):
        x = 126+i*115
        t = i*3.6+1
        style += (f"@keyframes pick{i} " + "{0%," + f"{t:.1f}%" + "{opacity:0;transform:scale(.62)}"
                  + f"{t+2:.1f}%" + "{opacity:1;transform:scale(1.25)}" + f"{t+4:.1f}%,91%"
                  + "{opacity:1;transform:scale(1)} 96%,100%{opacity:0;transform:scale(.86)}}\n")
        body += (f'<g transform="translate({x} 476)"><use href="#star" fill="#364c68" stroke="#6883a6"/>'
                 f'<use href="#star" class="motion-only star" fill="url(#gold)" stroke="#ffce84" style="--select:pick{i}"/>'
                 '<use href="#star" class="still" fill="url(#gold)" stroke="#ffce84"/></g>')
    body += (label(80, 601, "Excellent  ·  5 out of 5", 38, "#ffda90", 650).replace('<text ', '<text class="rating" ') +
             path("M82 664H579", "#47668a", 2) +
             label(81, 727, "Example only", 30, "#e5efff", 620) +
             label(81, 774, "Use the links to open an issue.", 30, MUTED, 450) +
             panel(708, 74, 822, 713, "#4e789b", "#08182e", 39) +
             label(770, 173, "Leave a note", 49, INK, 680))
    inputs = (("Subject", "Profile feedback — 5/5", 265, 483, ".22;.385", 3.04),
              ("Suggestion", "Show more robot test runs.", 475, 562, ".422;.63", 5.91))
    for i, (title, message, y, width, timing, delay) in enumerate(inputs):
        k = "note"+str(i)
        defs += animated_clip(k, 790, y+13, 69, (0, 0, width, width, 0, 0), f"0;{timing};.912;.95;1", 14)
        body += (label(771, y-18, title, 27, "#bad4ed", 600) +
                 rect(770, y, 696, 106, "#122b48", 17, "#43698b", 'stroke-width="2"') +
                 rect(770, y, 696, 106, "none", 17, MINT, f'stroke-width="3" class="focus" style="--start:{delay}s"') +
                 f'<g clip-path="url(#{k})" class="motion-only">' +
                 label(806, y+64, message, 30, INK, 540, True) + '</g><g class="still">' +
                 label(806, y+64, message, 30, INK, 540, True) + '</g>')
    prompt = label(1118, 697, "Submit feedback", 34, "#07233c", 730, False, "middle")
    body += ('<g class="button">' + rect(770, 634, 696, 102, "url(#send)", 19) +
             '<g class="pending motion-only">' + prompt + '</g><g class="confirm motion-only">' +
             label(1118, 696, "✓  Thank you, feedback sent", 31, "#07233c", 715, False, "middle") +
             '</g><g class="still">' + prompt + '</g></g>' +
             circle(1368, 685, 28, "none", 'stroke="#fff" stroke-width="3.5" class="ripple motion-only"') +
             '<g class="mouse motion-only"><animateMotion dur="14s" repeatCount="indefinite" calcMode="linear" '
             'path="M1510 456C1385 435 1420 655 1368 685" keyTimes="0;.56;.723;1" keyPoints="0;0;1;1"/>' +
             path("M0 0L7 64L22 49L35 75L49 68L36 42L58 41Z", "#041733", 5, 'stroke-linejoin="round"', "#fff") + '</g>')
    return svg(1600, 860, "How to rate the profile",
               "An illustrative five-star review. Use one of the five GitHub links outside this animation to write a real issue.",
               defs, style, canvas(1600, 860, body))



def footer():
    w, h = 1200, 800
    defs = (TAIL + gradient("cubeFace", ("#b7eafa", "#649af9")) +
            gradient("waveTone", ("#79dafc", "#2688cc"), "0,1") +
            '<g id="cube" stroke="#b5ecff" stroke-width="1.2" stroke-linejoin="round">'
            '<path d="M0-21L19-10L0 1L-19-10Z" fill="url(#cubeFace)"/>'
            '<path d="M-19-10L0 1V22L-19 11Z" fill="#306baa"/>'
            '<path d="M0 1L19-10V11L0 22Z" fill="#168899"/></g>'
            '<path id="wave" fill="url(#waveTone)" d="M0 0q150-38 300 0t300 0t300 0t300 0t300 0t300 0t300 0t300 0v86H0Z"/>')
    style = SYMBOLS + """
.twinkle {transform-box:fill-box;transform-origin:center;animation:sway 3.3s ease-in-out infinite}
@keyframes sway {0%,100%{transform:rotate(-9deg);opacity:.68}50%{transform:rotate(10deg);opacity:1}}
"""
    body = (photo("night.jpg", 0, 0, w, h) + stars(w, 533, 58) + meteor(980, 37, .4, 8, 3.5) +
            meteor(597, 6, .25, 11, .25) +
            label(600, 85, "Let’s build something together", 48, INK, 740, False, "middle"))
    for i, (x, y, scale) in enumerate(((114, 68, .82), (1038, 104, .55), (87, 483, .65), (1104, 466, .92))):
        body += (f'<g transform="translate({x} {y}) scale({scale})"><g class="bob" opacity=".75" '
                 f'style="--delay:-{i*1.4:.1f}s"><use href="#cube"/></g></g>')
    for i, domain in enumerate(PROFILE["domains"]):
        x, y = 39 + (i%3)*380, 130+(i//3)*145
        col = (MINT, "#87defa", "#a2baff", BLUE, "#c9aeff", "#ffc07f")[i]
        body += (rect(x, y, 360, 128, "#0b2442", 21, "#406385", 'fill-opacity=".76" stroke-opacity=".9"') +
                 circle(x+60, y+64, 34, "none", f'stroke="{col}" stroke-width="1.8" class="turn" '
                        f'stroke-dasharray="5 7" style="--period:{12+i}s" opacity=".68"') +
                 icon(i, x+60, y+64, .74, col, round(.9*i, 2)) +
                 label(x+113, y+41, domain["title"], 24, col, 690) +
                 label(x+113, y+75, domain["footer"][0], 19, "#ddeaff", 480) +
                 label(x+113, y+101, domain["footer"][1], 19, "#c7d8f1", 480))
    for i, (x, width, text) in enumerate(zip((182, 434, 685), (226, 226, 334), PROFILE["footer_pills"])):
        body += (rect(x, 436, width, 45, "#091d39", 23, "#4777a5", 'fill-opacity=".78"') +
                 label(x+width/2, 466, text, 18, "#c6e5ff", 600, True, "middle"))
    body += (rect(344, 506, 512, 55, "#061a34", 27, "#4f9fbc", 'fill-opacity=".77"') +
             circle(395, 534, 7, MINT, 'class="pulse" filter="url(#glow)"') +
             label(624, 542, PROFILE["collaboration_banner"], 23, INK, 625, False, "middle") +
             '<rect x="412" y="711" width="376" height="55" rx="27" fill="#061636" opacity=".69"/><g transform="translate(453 739)"><g class="twinkle">' +
             path(star_polygon(14), GOLD, 2, fill=GOLD) + '</g></g>' +
             label(620, 749, "Thanks for visiting", 28, "#fff7df", 690, False, "middle"))
    for i, seconds in enumerate((10, 14, 18)):
        a, b = (-600, 0) if i == 1 else (0, -600)
        body += (f'<g transform="translate(0 {781+8*i})" opacity="{.13+i*.05:.2f}">'
                 '<g class="motion-only"><use href="#wave"/>'
                 f'<animateTransform attributeName="transform" type="translate" from="{a} 0" to="{b} 0" dur="{seconds}s" '
                 'repeatCount="indefinite"/></g><use class="still" href="#wave"/></g>')
    return svg(w, h, PROFILE["collaboration_banner"],
               "The robot looks back at the observatory. " + PROFILE["collaboration"],
               defs, style, canvas(w, h, body, 28))
