"""Public snapshot and a separate deterministic robotics demonstration."""
from math import cos, pi, sin
import re
from drawing import (
    BLUE, GOLD, INK, MINT, MUTED, PHASE_COLORS, PROFILE, PURPLE,
    animated_clip, canvas, circle, gradient, label, panel, path, rect,
    space, svg, xml,
)


def derive_stats(stats):
    from datetime import date, datetime, timedelta, timezone

    start = date.fromisoformat(stats["calendar_start"])
    end = date.fromisoformat(stats["calendar_end"])
    active = {date.fromisoformat(day): count for day, count in stats["active_days"].items()}
    run_start = longest_start = longest_end = None
    current = longest = 0
    for i in range((end - start).days + 1):
        day = start + timedelta(days=i)
        if not active.get(day, 0):
            current = 0
            continue
        if not current:
            run_start = day
        current += 1
        if current > longest:
            longest, longest_start, longest_end = current, run_start, day
    longest_range = "NO ACTIVE DAYS"
    if longest_start == longest_end and longest_start:
        longest_range = longest_start.strftime("%d %b %Y").upper()
    elif longest_start:
        longest_range = f"{longest_start:%d %b %Y} – {longest_end:%d %b %Y}".upper()

    heat_start = end - timedelta(days=(end.weekday() + 1) % 7 + 24 * 7)
    heatmap = []
    for i in range(25):
        week = [heat_start + timedelta(days=i * 7 + j) for j in range(7)]
        heatmap.append([active.get(day, 0) if start <= day <= end else None for day in week])

    hours = [0] * 24
    for timestamp in stats["commit_timestamps"]:
        hour = datetime.fromisoformat(timestamp.replace("Z", "+00:00")).astimezone(timezone.utc).hour
        hours[hour] += 1
    return {**stats, "total": sum(active.values()), "current_streak": current,
            "longest_streak": longest, "longest_range": longest_range,
            "heatmap": heatmap, "hourly_commits": hours}


def reel(value, x, y, key, color=INK, align="start"):
    glyph = 36
    step = 68
    value = str(value)
    x = x - len(value) * glyph / 2 if align == "middle" else x
    clip = f'<clipPath id="{key}"><rect x="{x-3}" y="{y-50}" width="{len(value)*glyph+5}" height="63"/></clipPath>'
    text_layer = []
    for i, char in enumerate(value):
        if not char.isdecimal():
            text_layer.append(label(x + i * glyph, y, char, 58, color, 800, True))
            continue
        offset = -int(char) * step
        stack = "".join(label(x + i*glyph, y + j*step, j % 10, 58, color, 800, True) for j in range(20))
        text_layer.append(f'<g class="reel" transform="translate(0 {offset})" '
                          f'style="--end:{offset}px;--start:{offset - 10*step}px;--delay:{i*.09}s">{stack}</g>')
    return f'<defs>{clip}</defs><g clip-path="url(#{key})">{"".join(text_layer)}</g>'


def ring(x, y, radius, values, colors):
    body = circle(x, y, radius, "none", 'stroke="#313a54" stroke-width="11"')
    offset = 0
    for (_, value), color in zip(values, colors):
        segment = max(0, value)
        body += circle(x, y, radius, "none",
                       f'pathLength="100" stroke="{color}" stroke-width="11" stroke-linecap="butt" '
                       f'transform="rotate(-90 {x} {y})" stroke-dasharray="{segment} {100-segment}" '
                       f'stroke-dashoffset="{-offset}" class="ring" style="--arc:{segment};--rest:{100-segment}"')
        offset += value
    return body




def clock_chart(counts):
    cx, cy, high = 286, 536, max(counts)
    peak = [i for i, n in enumerate(counts) if n and n == high]
    sample = sum(counts)
    if not peak:
        headline, sub = "—", "No commits"
    elif len(peak) > 1:
        headline, sub = str(high), "Peak count"
    else:
        headline = f"{peak[0]:02}:00"
        sub = "UTC hour" if sample == 1 else "Peak UTC hour"
    part = circle(cx, cy, 180, "#081d38", 'stroke="#31557a" stroke-width="2"')
    for i, n in enumerate(counts):
        angle = i*pi/12-pi/2
        x, y = cx+200*cos(angle), cy+200*sin(angle)
        part += f'<g transform="rotate({i*15} {cx} {cy})">'
        part += rect(cx-6, cy-164, 12, 55, "#203d5c", 6)
        if n:
            height = max(4, round(n*55/high))
            part += rect(cx-6, cy-109-height, 12, height, "url(#temp)", 6,
                         extra=f'class="hour" style="--delay:{i*.025:.3f}s"')
            if n == high:
                part += circle(cx, cy-176, 5, MINT, 'class="pulse"')
        part += '</g>'
        if i % 3 == 0 or (len(peak) == 1 and i in peak):
            part += label(round(x, 1), round(y+6, 1), f"{i:02}", 18, MINT if n else MUTED, 640, True, "middle")
    part += label(cx, cy-2, headline, 47, INK, 760, True, "middle")
    part += label(cx, cy+37, sub, 20, MINT, 590, False, "middle")
    return part


def languages(x, y, title, values, samples, colors):
    part = label(x+184, y-45, title, 25, INK, 640)
    part += label(x+184, y-14, f"SAMPLE  /  {samples}", 15, MUTED, 600, True)
    if not values:
        return part + label(x+184, y+31, "No classified files", 20, MUTED) + ring(x+75, y, 60, [], colors)
    part += ring(x+75, y, 63, values, colors)
    part += label(x+75, y+10, f"{values[0][1]}%", 29, colors[0], 740, True, "middle")
    for i, ((name, share), color) in enumerate(zip(values, colors)):
        dy = y+25+int(i/2)*34
        dx = x+184+(i % 2)*196
        part += circle(dx+5, dy-6, 5, color)
        text = str(name) + (f"  {share}%" if len(values)>1 else "")
        part += label(dx+20, dy, text, min(22, int(263/max(1, len(text)))), "#e1edff", 550)
    return part


def github_stats():
    stats = PROFILE["stats"]
    defs, body = space(1200, 800)
    defs += gradient("temp", (MINT, "#0588fa"), "0,1") + gradient("streak", (BLUE, MINT))
    style = """
.reel { animation:reel 14s cubic-bezier(.18,.77,.36,1) var(--delay) infinite; }
.hour { transform-box:fill-box; transform-origin:50% 100%; animation:hour 14s var(--delay) infinite; }
.ring { animation:ring 14s ease-out infinite; }
@keyframes reel { 0% { transform:translateY(var(--start)) } 16%,100% { transform:translateY(var(--end)) } }
@keyframes hour { 0% {transform:scaleY(.01)} 15%,100% {transform:scaleY(1)} }
@keyframes ring { 0% { stroke-dasharray:0 100 } 20%,100% { stroke-dasharray:var(--arc) var(--rest) } }
"""
    start, end = stats["calendar_start"], stats["calendar_end"]
    period = f"{start}  —  {end}"
    current, longest = stats["current_streak"], stats["longest_streak"]
    body += (label(51, 74, "Public activity", 46, INK, 745) +
             label(1145, 68, period, 21, "#bfdbef", 560, True, "end") +
             path("M52 105H1148M52 269H1148", "#365473", 1.5) +
             path("M410 134v105M783 134v105", "#3f5779", 1.5))
    for i, (n, title, note, col) in enumerate((
        (stats["total"], "Contributions", "Calendar total", MINT),
        (current, "Current streak", f'As of {end}', BLUE),
        (longest, "Longest streak", stats["longest_range"], "#ffbe7e"),
    )):
        x = (54, 450, 822)[i]
        body += label(x, 143, title, 23, "#d7e5fa", 530)
        body += reel(n, x, 212, "digits"+str(i), col)
        if i:
            body += label(x+len(str(n))*36+10, 209, "day" if n == 1 else "days", 22, col)
        body += label(x, 244, note, 16, MUTED, 570, True)
    body += circle(702, 190, 37, "none", 'stroke="#294660" stroke-width="8"')
    if current:
        portion = min(100, round(current*100/max(1,longest), 2))
        body += circle(702, 190, 37, "none", f'pathLength="100" transform="rotate(-90 702 190)" '
                       f'class="ring" stroke="url(#streak)" stroke-width="8" stroke-dasharray="{portion} {100-portion}" '
                       f'style="--arc:{portion};--rest:{100-portion}"')
    body += path("M702 171v20l12 9", BLUE, 4, 'stroke-linecap="round" stroke-linejoin="round"')
    body += (label(53, 314, "Commits by hour", 26, INK, 660) +
             label(465, 312, "UTC   /   24 H", 17, MUTED, 600, True, "end") +
             clock_chart(stats["hourly_commits"]) +
             path("M546 305v450 M587 521H1140", "#35577c", 1.5) +
             label(594, 314, "Languages", 26, INK, 660) +
             languages(593, 420, "By repository", stats["repo_languages"], stats["repo_sample_size"],
                       (MINT, PURPLE, GOLD, BLUE)) +
             languages(593, 635, "By commit", stats["commit_languages"], stats["commit_language_sample_size"],
                       ("#ffb779", "#8ccfff", PURPLE, MINT)))
    n = stats["commit_sample_size"]
    body += (label(288, 775, f"{n} public commit" + ("s" if n != 1 else "") + " sampled", 18, MUTED, 500, False, "middle") +
             label(595, 769, "Snapshot  /  "+stats["date"], 17, MUTED, 540, True))
    return svg(1200, 800, "GitHub activity",
               f'{stats["total"]} calendar contributions from {start} to {end}. Current streak {current} days, '
               f'longest {longest} days. The clock covers {n} sampled commits.',
               defs, style, canvas(1200, 800, body))



def code_text(x, y, source):
    keys = {"from", "import", "as", "for", "in", "or", "not", "assert", "True"}
    calls = {"range", "zeros", "append", "int", "bool", "print", "len", "any"}
    pattern = r'''(f?"[^"]*"|#[^\n]*|\b\w+\b)'''
    pieces = []
    for token in re.split(pattern, source):
        color = INK
        if token in keys:
            color = "#d1afff"
        elif token in calls:
            color = MINT
        elif token.startswith(('"', 'f"')) or token.isdigit():
            color = "#ffd48e"
        elif token.startswith("#"):
            color = MUTED
        pieces.append(f'<tspan fill="{color}">{xml(token)}</tspan>')
    width = len(source)*17
    return (f'<text class="mono" x="{x}" y="{y}" xml:space="preserve" textLength="{width}" '
            f'lengthAdjust="spacingAndGlyphs" font-size="28">{"".join(pieces)}</text>')


def editor(i, animated=True):
    phase, color = PROFILE["phases"][i], PHASE_COLORS[i]
    offset = i*4-12
    attrs = f'class="motion-only phase" style="--phase:{offset}s"' if animated else 'class="still"'
    x = 223 + i*233
    part = (f'<g {attrs}>' +
            rect(48, 143, 925, 426, "none", 26, color, 'stroke-width="3" stroke-opacity=".63"') +
            rect(x, 158, 208, 46, color, 13, extra='fill-opacity=".14"') +
            label(x+104, 190, phase["filename"], 25, color, 620, True, "middle"))
    for j, source in enumerate(phase["code"]):
        y = 281+j*56
        part += label(117, y, f"{j+1:02}", 22, "#809dba", 500, True, "end")
        source_text = code_text(146, y, source)
        if not animated:
            part += source_text
            continue
        w = len(source)*17+4
        delay = offset + j*.61
        key = f"code-{i}-{j}"
        clip = animated_clip(key, 143, y-31, 42, (0, w, w, 0, 0), "0;.042;.332;.333;1", 12, delay)
        part += (f'<defs>{clip}</defs><g clip-path="url(#{key})">{source_text}</g>' +
                 rect(146, y-23, 3.6, 30, color, 1, extra=f'class="caret" style="--delay:{delay}s;--width:{w-4}px"'))
    return part + '</g>'


def route_panel():
    # This is the same right-first, single-example path as the three editable code tabs.
    blocked = {(y, 3) for y in range(3)} | {(y, 6) for y in range(3, 6)}
    points = [(0, 0)]
    for _ in range(14):
        r, c = points[-1]
        d = int(c == 7 or (r, c+1) in blocked)
        points.append((r+d, c+1-d))
    assert points[-1] == (7, 7) and not set(points) & blocked
    def xy(rc):
        return 1134+rc[1]*42, 223+rc[0]*42
    track = "M" + " L".join("%d %d" % xy(cell) for cell in points)
    part = (panel(1003, 143, 548, 426) +
            label(1034, 186, "Occupancy grid", 25, INK, 650) +
            label(1517, 185, "8 × 8", 23, MINT, 600, True, "end"))
    for r in range(8):
        for c in range(8):
            x, y = xy((r, c))
            part += rect(x-18, y-18, 36, 36, "#1d3c5a", 6)
            if (r, c) in blocked:
                part += (rect(x-18, y-18, 36, 36, "#ce7049", 6, "#ffb27a", 'class="obstacle"') +
                         path(f"M{x-7} {y-7}l14 14m-14 0 14-14", "#ffdfc4", 2.7, 'class="obstacle"'))
    part += (label(1097, 232, "A", 26, MINT, 690, True, "end") +
             label(1464, 526, "B", 26, PURPLE, 690, True) +
             circle(*xy(points[0]), 10, MINT) + circle(*xy(points[-1]), 12, PURPLE) +
             path(track, "url(#route)", 8, 'pathLength="100" stroke-dasharray="100" stroke-linejoin="round" '
                  'stroke-linecap="round" class="route"') +
             '<g class="motion-only"><circle r="18" fill="#08182e" stroke="#e4ffff" stroke-width="4"/>'
             '<circle r="7" fill="#6cf3d8"/>'
             f'<animateMotion path="{track}" keyPoints="0;0;1;1" keyTimes="0;.333333;.65;1" '
             'calcMode="linear" dur="12s" repeatCount="indefinite"/></g>')
    for k, rc in enumerate(points):
        x, y = xy(rc)
        part += circle(x, y, 5, "#f3f1ff", f'class="check" style="--delay:{k*.135:.3f}s"')
    for i, msg in enumerate(("6 blocks", "14 moves", "Verified")):
        part += (f'<g class="phase motion-only" style="--phase:{i*4-12}s">' +
                 label(1278, 550, msg, 18, PHASE_COLORS[i], 650, True, "middle") + "</g>")
    part += '<g class="still">' + label(1278, 550, "Verified", 18, PURPLE, 650, True, "middle") + '</g>'
    return part


def calendar_panel():
    heatmap = PROFILE["stats"]["heatmap"]
    active = sum(1 for week in heatmap for count in week if count)
    part = (panel(1003, 636, 548, 274) +
            label(1033, 683, "Public activity", 25, INK, 650) +
            label(1522, 682, "25 WEEKS", 19, MUTED, 620, True, "end"))
    palette = ("#21415d", "#2b7e8b", "#40cfb3", "#66ead2", "#acf8e3")
    for i, week in enumerate(heatmap):
        part += f'<g class="wave" style="--wave:{-i*.13:.2f}s">'
        for j, count in enumerate(week):
            col = palette[min(4,count)] if count is not None else "#102943"
            part += rect(1031+i*19.8, 707+j*20, 15.8, 15.8, col, 3.4)
        part += '</g>'
    part += ('<g class="motion-only" clip-path="url(#heat)">' +
             rect(1020, 702, 100, 147, "url(#sweep)", extra='class="sweep"') + '</g>' +
             label(1034, 884, f'{active} active day' + ('s' if active != 1 else ''), 20, MUTED, 550) +
             label(1520, 884, PROFILE["stats"]["calendar_end"], 19, "#b1d9ea", 540, True, "end"))
    return part



def spent_my_time():
    defs, body = space(1600, 960, "#122544")
    defs += (gradient("route", PHASE_COLORS) + gradient("bar", PHASE_COLORS, "1,0") +
             '<linearGradient id="sweep"><stop stop-color="#fff" stop-opacity="0"/>'
             '<stop offset=".5" stop-color="#fff" stop-opacity=".15"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
             '<clipPath id="heat"><rect x="1030" y="706" width="495" height="143"/></clipPath>')
    style = """
.phase { opacity:0; animation:phase 12s steps(1,end) var(--phase) infinite }
.caret { opacity:0; animation:caret 12s linear var(--delay) infinite }
.wave { transform-box:fill-box;transform-origin:center;animation:wave 6s ease-in-out var(--wave) infinite }
.sweep { animation:sweep 5s linear infinite }
.route { animation:plan 12s linear infinite }
.check { animation:check 12s linear var(--delay) infinite }
.obstacle { animation:block 12s linear infinite }
.progress { transform-box:fill-box;transform-origin:left;animation:var(--segment) 12s linear infinite }
@keyframes phase { 0%{opacity:1} 33.333333%,100%{opacity:0} }
@keyframes caret { 0%{opacity:1;transform:translateX(0)} 2%{opacity:.54} 4.2%{opacity:1;transform:translateX(var(--width))} 4.3%,100%{opacity:0;transform:translateX(var(--width))} }
@keyframes wave { 0%,25%,100%{transform:scaleY(.94)} 13%{transform:scaleY(1)} }
@keyframes sweep { from{transform:translateX(-100px)} to{transform:translateX(520px)} }
@keyframes plan { 0%,33.333%{stroke-dashoffset:100} 65%,100%{stroke-dashoffset:0} }
@keyframes check { 0%,66.67%,78%,100%{opacity:0} 67%,74%{opacity:1} }
@keyframes block { 0%,3%{opacity:.14} 17%,100%{opacity:1} }
@keyframes leg0 { 0%{transform:scaleX(0)} 33.3333%,100%{transform:scaleX(1)} }
@keyframes leg1 { 0%,33.3333%{transform:scaleX(0)} 66.6667%,100%{transform:scaleX(1)} }
@keyframes leg2 { 0%,66.6667%{transform:scaleX(0)} 100%{transform:scaleX(1)} }
"""
    body += (label(48, 92, "A route in 14 steps", 62, INK, 740) +
             label(1548, 84, "PYTHON    /    12 s DEMO", 25, MINT, 640, True, "end") +
             panel(48, 143, 925, 426, "#395e83", "#061426", 26) +
             path("M48 220H973", "#325474", 2))
    for i, color in enumerate(("#ff7a78", "#ffc463", "#4cdeb3")):
        body += circle(88+32*i, 180, 10, color)
    phases = PROFILE["phases"]
    for i, phase in enumerate(phases):
        body += label(327+233*i, 190, phase["filename"], 25, MUTED, 550, True, "middle")
    body += "".join(editor(i) for i in range(3)) + editor(2, False) + route_panel() + calendar_panel()
    body += (path("M56 604H1544", "#355271", 5) + path("M56 604H1544", "url(#bar)", 4, 'opacity=".7"') +
             '<circle class="motion-only" cx="56" cy="604" r="10" fill="white" filter="url(#glow)">'
             '<animate attributeName="cx" from="56" to="1544" dur="12s" repeatCount="indefinite"/></circle>')
    for i, (phase, color) in enumerate(zip(phases, PHASE_COLORS)):
        x = 48+315*i
        attr = f'style="--phase:{i*4-12}s"'
        body += (panel(x, 636, 295, 274, "#375979") +
                 rect(x, 636, 295, 274, "none", 24, color, f'class="phase motion-only" stroke-width="3" {attr}') +
                 label(x+23, 689, phase["name"], 33, color, 730) +
                 label(x+24, 748, phase["description"][0], 19.2, INK, 520) +
                 label(x+24, 780, phase["description"][1], 19.2, "#c8d9f1", 480) +
                 rect(x+23, 824, 247, 8, "#25425e", 4) +
                 rect(x+23, 824, 247, 8, color, 4, extra=f'class="progress" style="--segment:leg{i}"') +
                 label(x+23, 878, f"{i*4:02}–{(i+1)*4:02} s", 19, color, 630, True) +
                 label(x+269, 878, "33⅓%", 19, MUTED, 530, False, "end"))
    return svg(1600, 960, "Sense, plan, verify",
               "Three four-second code samples show a 14-step route through six obstacles. The adjacent 25-week calendar is a GitHub snapshot.",
               defs, style, canvas(1600, 960, body))
