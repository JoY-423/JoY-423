"""Verify output determinism, SVG safety and links without network access."""
import re
import sys
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit
from xml.etree import ElementTree as Tree

sys.dont_write_bytecode = True
from build_profile import CARDS, PROFILE, REPOSITORY, ROOT, derive_stats, readme


class Readme(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.links = []
        self.anchors = set()
        self.files = set()
        self.sources = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        assert tag not in ("svg", "script", "style", "iframe"), tag
        if tag not in ("img", "br", "source", "hr"):
            self.stack.append(tag)
        if "id" in a:
            assert a["id"] not in self.anchors
            self.anchors.add(a["id"])
        if tag == "a" and "href" in a:
            self.links.append(a["href"])
        if tag == "source":
            self.sources.append(a["srcset"])
        if tag == "img":
            assert a.get("alt") and a.get("src")
            src = a["src"]
            if src.startswith("./assets/"):
                assert a["width"] == "100%"
                assert src.split("/")[-1] in {p.name for p in (ROOT / "assets").iterdir()}
                assert (ROOT/src).is_file()
                self.files.add(src)
            else:
                assert src.startswith("https://")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        assert self.stack and self.stack.pop() == tag, tag


def check_svg(name, make):
    data = (ROOT / "assets" / (name+".svg")).read_text(encoding="utf-8")
    assert data == make(), "Outdated asset: " + name
    tree = Tree.fromstring(data)
    assert tree.attrib["viewBox"] == "0 0 "+tree.attrib["width"]+" "+tree.attrib["height"]
    assert "prefers-reduced-motion: reduce" in data and "@keyframes" in data
    assert "@import" not in data and "http" not in data.replace("http://www.w3.org/2000/svg", "")
    assert tree.find("{*}title").text and tree.find("{*}desc").text
    ids, refs = set(), set(re.findall(r"url\(#([-\w]+)\)", data))
    for el in tree.iter():
        assert el.tag.rsplit("}", 1)[-1] not in ("script", "foreignObject", "iframe")
        for key, value in el.attrib.items():
            assert not key.lower().startswith("on")
            if key == "id":
                assert value not in ids, (name, value)
                ids.add(value)
            if key.endswith("href"):
                if value.startswith("#"):
                    refs.add(value[1:])
                else:
                    assert value.startswith("data:image/jpeg;base64,")
    assert refs <= ids, (name, refs - ids)
    print(f"OK  {name}.svg")


def main():
    PROFILE["stats"] = derive_stats(PROFILE["stats"])
    for k, fn in CARDS.items():
        check_svg(k, fn)
    document = (ROOT/"README.md").read_text(encoding="utf-8")
    assert document == readme(), "Regenerate README.md"
    assert "YOUR-USERNAME" not in document
    page = Readme()
    page.feed(document)
    page.close()
    assert not page.stack, page.stack
    for href in page.links:
        if href.startswith("#"):
            assert href[1:] in page.anchors
        else:
            assert href.startswith("https://"), href
    assert all(f"./assets/{name}.svg" in page.files for name in CARDS)
    ratings = [url for url in page.links if "/issues/new?" in url]
    assert len(ratings) == 5
    for n, url in enumerate(ratings, 1):
        assert url.startswith(REPOSITORY+"/issues/new?")
        query = parse_qs(urlsplit(url).query)
        assert query["title"][0].endswith(f"{n}/5")
        assert query["template"] == ["profile-feedback.md"]
        assert (ROOT / ".github/ISSUE_TEMPLATE" / query["template"][0]).is_file()
    snake_path = ROOT/".github/workflows/snake.yml"
    assert len(page.sources) == 2
    names = {url.rsplit("/", 1)[-1] for url in page.sources}
    assert names == {"github-contribution-grid-snake-dark.svg", "github-contribution-grid-snake.svg"}
    if snake_path.is_file():
        workflow = snake_path.read_text(encoding="utf-8")
        assert all(name in workflow for name in names)
    else:
        print("No scheduled snake workflow in this checkout. Verify the published output branch separately.")
    for phase in PROFILE["phases"]:
        compile("\n".join(phase["code"]), phase["filename"], "exec")
    print("OK  README, images, internal links, five issue links, snake filenames and Python sample syntax")


if __name__ == "__main__":
    main()
