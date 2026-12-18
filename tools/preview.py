"""Create a portable, offline review copy of the generated HTML-based README."""
from base64 import b64encode
from datetime import date, timedelta
from html import unescape
import re
from urllib.parse import urlsplit

from drawing import MINT, PROFILE, ROOT, rect, svg, xml


def calendar_preview():
    """A local animation over the snapshot. The public README uses the Action's assets."""
    stats = PROFILE["stats"]
    start, end = (date.fromisoformat(stats[k]) for k in ("calendar_start", "calendar_end"))
    first = start - timedelta(days=(start.weekday()+1) % 7)
    n = ((end-first).days//7)+1
    active = stats["active_days"]
    content = []
    route = [(0, 3)]
    for x in range(n):
        for y in range(7):
            day = first+timedelta(days=x*7+y)
            if not start <= day <= end:
                continue
            count = active.get(day.isoformat(), 0)
            color = ("#27435c", "#267f89", "#38bda8", "#63d5cd", "#b0f7db")[min(4,count)]
            content.append(rect(x*18+10, y*18+11, 14, 14, color, 3))
            if count:
                route.append((x, y))
    route.append((n-1, 3))
    # Follow the cells on horizontal and vertical grid edges.
    ps = [route[0]]
    for x, y in route[1:]:
        ps.extend([(x, ps[-1][1]), (x, y)])
    ps += ps[-2::-1]
    line = "M" + " L".join(f"{x*18+17} {y*18+18}" for x,y in ps)
    for i in range(7, -1, -1):
        content.append(f'<g class="motion-only" opacity="{1-i*.087:.3f}">'
                       f'<animateMotion path="{line}" dur="15s" begin="{-2.6+i*.12}s" repeatCount="indefinite"/>'
                       + rect(-7, -7, 14, 14, MINT if i else "#f1d393", 4) + '</g>')
    return svg(n*18+16, 145, "Local calendar preview", "Offline illustration using the saved calendar.", "",
               "", rect(0, 0, n*18+16, 145, "#0d2036", 15)+"".join(content))


def encode(data, mime="image/svg+xml"):
    return f'data:{mime};base64,'+b64encode(data).decode("ascii")


def asset(match):
    source, alt = (unescape(value) for value in match.groups())
    if source.startswith("./assets/"):
        file = ROOT/source
        is_card = file.suffix == ".svg"
        src = encode(file.read_bytes(), "image/svg+xml" if is_card else "image/jpeg")
        category = "art" if is_card and file.stem != "robolab" else "cover"
        return f'<img class="{category}" data-asset="{file.stem}" src="{src}" width="100%" alt="{xml(alt)}"/>'
    if "readme-typing-svg" in source:
        return f'<span class="typed">{xml(alt)}</span>'
    color = "#285271"
    suffix = ""
    if "shields.io/badge/" in source:
        color = "#" + urlsplit(source).path.rsplit("-", 1)[-1]
        if not re.fullmatch("#[A-Fa-f0-9]{6}", color):
            color = "#285271"
        if "for-the-badge" in source:
            suffix = " large"
        if alt.startswith("Give "):
            alt = "★ "+alt.split()[1]+" / 5"
            suffix = " grade"
    return f'<span class="tag{suffix}" style="background:{color}">{xml(alt)}</span>'


def save_preview(document):
    output = ROOT.parent/"动态预览.html"
    # The README uses only GitHub-compatible HTML. No Markdown converter or third-party
    # service is needed in this local viewer.
    page = re.sub(r'<picture>.*?</picture>', "@@CALENDAR@@", document, flags=re.S)
    page = re.sub(r'<img src="([^"]+)" alt="([^"]+)"[^>]*>', asset, page)
    snapshot = encode(calendar_preview().encode())
    page = page.replace("@@CALENDAR@@", f'<img class="calendar" src="{snapshot}" alt="Local contribution preview"/>'
                        '<br/><sub lang="zh">本地按公开日历绘制，发布后的贪吃蛇由 GitHub Actions 生成。</sub>')
    template = (ROOT/"tools"/"review.html").read_text(encoding="utf-8")
    rendered = template.replace("@@NAME@@", xml(PROFILE["display_name"])).replace(
        "@@USER@@", xml(PROFILE["username"])).replace("@@PAGE@@", page)
    output.write_bytes(rendered.encode("utf-8"))
