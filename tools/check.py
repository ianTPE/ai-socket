"""Check preview routes, page links, essay guides and lab figures offline, using only the Python standard library."""

from collections import Counter
from html.parser import HTMLParser
from http.client import HTTPResponse
from io import BytesIO
from itertools import permutations, product
import json
import re
import subprocess
import sys
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree
from preview import FILES, NAV_PAGES, PAGES, PREFIX, ROOT, SITE_PAGES, Preview


LANGUAGES = {"": "en", "zh-tw/": "zh-Hant-TW"}
PRODUCT_SOURCES = {"about.fb.com", "muse.ai", "support.google.com"}
SPEC_SOURCES = {"datatracker.ietf.org", "agentliaisonprotocol.org", "github.com"}
TIMESTAMP_REFERENCES = {"https://opentimestamps.org/", "https://www.rfc-editor.org/rfc/rfc3161.html"}
# For each specification page: its Markdown source, number of sections and allowed external domains.
SPECS = {
    "spec.html": ("ai-socket-evidence-verification-v0.1", 11, SPEC_SOURCES),
    "spec-v02.html": ("ai-socket-governance-and-succession-v0.2", 12, {"github.com"}),
}
# Extra full URLs allowed on individual pages.
PAGE_REFERENCES = {
    "index.html": {
        "https://about.fb.com/news/2026/12/muse-network-connect-your-muses-and-get-more-done-together/",
        "https://openai.com/index/introducing-dots/",
        "https://docs.grok.com/grok-bot/overview",
    },
    "questions.html": TIMESTAMP_REFERENCES,
}
# The four case groups on the case page.
CASE_GROUPS = (
    ("orders", (1, 4, 6, 7)), ("daily", (2, 3, 5, 9)), ("rules", (8, 10)), ("decides", (11, 12, 13, 14)),
)
# Case anchors on the case page, in case order from 01 to 14.
CASE_ANCHORS = (
    "hotel", "coffee", "folding-keyboard", "lunchboxes", "airport-detour", "handoff", "stolen-key",
    "platform-rules", "offline-desk", "public-order", "insolvency-takeover", "guardianship",
    "death-succession", "dual-trust",
)
CASE_COUNT = 14
# The home page text must link to each of these pages. The main menu alone does not count.
HOME_TARGETS = {"./questions.html", "./framework.html", "./lab.html", "./spec.html", "./spec-v02.html", "./essays.html"}
SOCKET_COUNT = 18
# Verifiers and test vectors. The README states the size of the extended sets, so the counts are checked too.
VECTOR_SUITES = (
    ("verify.py", "test-vectors-v0.1.json", 19, 0),
    ("verify.py", "test-vectors-v0.1-extended.json", 209, 51),
    ("verify_v02.py", "test-vectors-v0.2.json", 122, 72),
    ("verify_v02.py", "test-vectors-v0.2-extended.json", 1081, 214),
)


class Request:
    """Keep the input and output of the same HTTP handler in memory."""

    def __init__(self, path):
        self.source = BytesIO(f"GET {path} HTTP/1.0\r\n\r\n".encode())
        self.result = BytesIO()

    def makefile(self, *args):
        return self.source

    def sendall(self, data):
        self.result.write(data)


class QuietPreview(Preview):
    def log_message(self, *args):
        pass


def get(path, expected=200):
    request = Request(path)
    QuietPreview(request, ("127.0.0.1", 0), None)
    request.source = BytesIO(request.result.getvalue())
    response = HTTPResponse(request)
    response.begin()
    assert response.status == expected, (path, response.status)
    return response


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.main_links = []
        self.sources = []
        self.inputs = {}
        self.labels = []
        self.tags = []
        self.stack = []
        self.groups = []
        self.nav = []
        self.current = []
        self.switches = []
        self.sections = []
        self.lang = None
        self.spec_text = []
        self.path = path
        self.name = path.rsplit("/", 1)[1]
        self.feed(get(path).read().decode())
        self.close()
        assert not self.stack, (path, self.stack)
        for tag in ("html", "head", "title", "body", "main", "nav", "h1"):
            assert self.tags.count(tag) == 1, (path, tag)
        assert set(self.labels) <= self.ids, (path, self.labels)

    def handle_data(self, data):
        if "section" in self.stack and self.name in SPECS:
            self.spec_text.append(data)

    def handle_starttag(self, tag, attrs):
        assert len(attrs) == len(dict(attrs)), (self.path, tag, attrs)
        attrs = dict(attrs)
        self.tags.append(tag)
        if tag == "html":
            self.lang = attrs["lang"]
        if tag not in ("img", "meta", "link", "input", "br", "hr"):
            self.stack.append(tag)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, (self.path, attrs["id"])
            self.ids.add(attrs["id"])
        for attr in ("aria-labelledby", "aria-describedby", "for", "aria-controls"):
            self.labels.extend(attrs.get(attr, "").split())
        if tag == "section" and "id" in attrs:
            self.sections.append(attrs["id"])
        if tag == "a" and "nav" in self.stack:
            self.nav.append(attrs["href"])
            if attrs.get("aria-current") == "page":
                self.current.append(attrs["href"])
        if tag == "a" and "lang-switch" in attrs.get("class", "").split():
            self.switches.append((attrs["href"], attrs["lang"], attrs["hreflang"]))
        if tag == "input":
            self.inputs[attrs.get("id") or attrs.get("value")] = attrs["type"]
        if tag == "a" and attrs["href"].startswith("https://"):
            # External material is only a source that readers can open. Every loaded asset must be local.
            url = urlsplit(attrs["href"])
            allowed = SPECS[self.name][2] if self.name in SPECS else PRODUCT_SOURCES
            listed = url.geturl() in PAGE_REFERENCES.get(self.name, ())
            assert listed or (url.netloc in allowed and url.path), url
            self.sources.append(attrs["href"])
        elif tag in ("a", "link"):
            self.links.append(attrs["href"])
            if "main" in self.stack:
                self.main_links.append(attrs["href"])
        if tag in ("img", "script"):
            self.links.append(attrs["src"])
        if tag == "img":
            assert "alt" in attrs
        if tag == "ul" and attrs.get("class") == "checks":
            self.groups.append(0)
        if tag == "li" and self.groups and self.stack[-2] == "ul":
            self.groups[-1] += 1

    def handle_endtag(self, tag):
        assert self.stack and self.stack[-1] == tag, (self.path, tag, self.stack)
        self.stack.pop()


def check_site():
    assert (ROOT / ".nojekyll").is_file()
    assert len(PAGES) == len(set(PAGES)) == 14
    for path in ("/", PREFIX.rstrip("/")):
        assert get(path, 302).getheader("Location") == PREFIX
    assert get(PREFIX + "zh-tw", 302).getheader("Location") == PREFIX + "zh-tw/"
    for path in ("/lab.html", PREFIX + "missing.html", PREFIX + "../index.html",
                 PREFIX + "zh-tw/../index.html", PREFIX + "zh-tw/assets/site.css"):
        get(path, 404)
    for folder in LANGUAGES:
        assert get(PREFIX + folder).read() == get(PREFIX + folder + "index.html").read()
    for name, kind in FILES.items():
        response = get(PREFIX + name)
        assert response.getheader("Content-Type") == kind
        assert response.read() == (ROOT / name).read_bytes()
        if name.endswith(".svg"):
            ElementTree.parse(ROOT / name)

    pages = {PREFIX + name: Page(PREFIX + name) for name in PAGES}
    anchors, links = 0, 0
    referenced = set()
    for page in pages.values():
        for url in page.links:
            assert url and not url.startswith("/") and url != "#", (page.path, url)
            dest = urlsplit(urljoin(page.path, url))
            assert not dest.scheme and not dest.netloc, url
            assert dest.path.startswith(PREFIX), dest.path
            if dest.path in pages and page.lang != pages[dest.path].lang:
                assert dest.path.rsplit("/", 1)[1] == page.path.rsplit("/", 1)[1], (page.path, url)
            assert get(dest.path).read(), url
            referenced.add(dest.path)
            if dest.fragment:
                assert dest.fragment in pages[dest.path].ids, (page.path, url)
                anchors += 1
            links += 1
    assert referenced == {PREFIX + name for name in FILES}
    for folder, lang in LANGUAGES.items():
        localized = {name: pages[PREFIX + folder + name] for name in SITE_PAGES}
        for name, page in localized.items():
            other = "" if folder else "zh-tw/"
            target = ("../" if folder else "./zh-tw/") + name
            assert page.lang == lang, page.path
            assert page.switches == [(target, LANGUAGES[other], LANGUAGES[other])], page.path
            assert page.ids == pages[PREFIX + other + name].ids, name
            assert page.nav == ["./" + item for item in NAV_PAGES], page.path
            assert page.current == ["./spec.html" if name in SPECS else "./" + name], page.path
        check_edition(localized, lang)
    check_moved_cases()
    print(f"{len(pages)} pages passed, with {links:,} internal links and asset references, including {anchors} anchor links.")
    print(f"{sum(len(page.sources) for page in pages.values())} external references checked by URL only, without connecting.")


def check_case_groups(html, path, item):
    """Groups, order within each group and headings are fixed, and every case appears exactly once."""
    groups = re.findall(
        r'<div class="case-group" role="group" aria-labelledby="group-(\w+)">\s*'
        r'<p class="group-name" id="group-(\w+)">[^<]+</p>\s*<div class="[\w-]+">(.*?)</div>', html, re.S)
    found = tuple((label, tuple(int(n) for n in re.findall(item, body))) for label, name, body in groups if label == name)
    assert found == CASE_GROUPS, (path, found)
    assert sorted(n for _, numbers in found for n in numbers) == list(range(1, CASE_COUNT + 1)), path


def check_socket_names(folder):
    """Text linking to a socket definition must match the formal name on the architecture page."""
    text = (ROOT / (folder + "framework.html")).read_text(encoding="utf-8")
    names = dict(re.findall(r'<div id="(socket-\d\d|governance)"><dt>([^<]+)', text))
    assert len(names) == SOCKET_COUNT + 1, folder
    for name in ("index.html", "questions.html", "lab.html", "essays.html"):
        html = (ROOT / (folder + name)).read_text(encoding="utf-8")
        for socket, label in re.findall(r'<a href="\./framework\.html#(socket-\d\d|governance)">(.*?)</a>', html):
            # Essays may describe the shared governance framework in their own words.
            if socket != "governance" or name == "questions.html":
                assert label == names[socket], (folder + name, socket, label)


def check_home(page, folder):
    """The home page introduces the project, links to every part of the site and states the test totals correctly."""
    assert page.tags.count("section") == 4, page.path
    assert PAGE_REFERENCES["index.html"] <= set(page.sources), page.path
    assert HOME_TARGETS <= {link.split("#")[0] for link in page.main_links}, page.path
    assert {"./questions.html#hotel", "./questions.html#custody", "./framework.html#responsibilities",
            "./framework.html#sockets"} <= set(page.main_links), page.path
    text = (ROOT / (folder + "index.html")).read_text(encoding="utf-8")
    for total in (sum(suite[2] for suite in VECTOR_SUITES), sum(suite[3] for suite in VECTOR_SUITES)):
        assert f" {total:,} " in text, (page.path, total)


def check_cases(page, folder):
    """Every case is told once, in order, with a story, three checks and its sockets."""
    path = ROOT / (folder + "questions.html")
    html = path.read_text(encoding="utf-8")
    check_case_groups(html, path, r'<span class="num">(\d\d)</span>')
    listed = re.findall(r'<a href="#([\w-]+)"><span class="num">(\d\d)</span>', html.split('<div class="reading">')[0])
    assert sorted(listed, key=lambda item: item[1]) == [(a, f"{n:02}") for n, a in enumerate(CASE_ANCHORS, 1)], path
    cases = re.findall(r'<article class="case">(.*?)</article>', html, re.S)
    assert len(cases) == CASE_COUNT, (path, len(cases))
    for number, (anchor, case) in enumerate(zip(CASE_ANCHORS, cases), 1):
        heading = re.search(r'<h3 id="([\w-]+)">\D+(\d\d)', case)
        assert heading and heading.groups() == (anchor, f"{number:02}"), (path, number)
        for part in ('<div class="exchange">', '<details class="case-checks"', '<ol class="steps">', '<p class="related">'):
            assert case.count(part) == 1, (path, anchor, part)
        assert case.count("<li>") == 3, (path, anchor)
    # The two-traveler test belongs to Case 05, and the stories never point back to the home page.
    assert 'id="loyalty-test"' in cases[4], path
    assert not any(link.startswith("./index.html") for link in page.main_links), path


def check_moved_cases():
    """Old bookmarks to cases on the home page must lead to the same cases on the case page."""
    script = (ROOT / "assets/cases.js").read_text(encoding="utf-8")
    listed = re.search(r"const CASES = \[(.*?)\];", script, re.S).group(1)
    assert tuple(re.findall(r'"([^"]+)"', listed)) == CASE_ANCHORS
    others = dict(re.findall(r'"(#[\w-]+)": "([\w-]+)"', script))
    assert others == {"#case-picker": "case-list", "#records": "hotel"}


def check_edition(pages, lang):
    home = pages["index.html"]
    cases = pages["questions.html"]
    architecture = pages["framework.html"]
    folder = "" if lang == "en" else "zh-tw/"
    check_home(home, folder)
    check_cases(cases, folder)
    check_socket_names(folder)
    assert {"case-list", "custody", "timestamp"} <= cases.ids
    assert TIMESTAMP_REFERENCES <= set(cases.sources)
    sockets = {f"socket-{i:02}" for i in range(1, SOCKET_COUNT + 1)}
    assert {x for x in architecture.ids if x.startswith("socket-")} == sockets
    assert {f"./framework.html#{s}" for s in sockets} | {"./framework.html#governance"} <= set(cases.links)
    assert "governance" in architecture.ids
    assert "./spec-v02.html" in architecture.links
    essays = pages["essays.html"]
    assert essays.sections == ["part-1", "part-2", "part-3"] and "contents" in essays.ids
    assert essays.tags.count("article") == 22
    for n in range(1, 23):
        assert essays.links.count(f"#essay-{n:02}") >= 2, n
    assert pages["framework.html"].groups == [13, 12, 9, 14]
    assert pages["framework.html"].sections == [
        "blueprint", "sockets", "adoption", "architecture", "loyalty", "portability", "rating", "dimensions", "lifecycle", "limits"]
    assert pages["questions.html"].sections == [
        "cases", "first", "derived", "learning", "inference", "others"]
    lab = pages["lab.html"]
    assert lab.sections == ["lists", "ranking", "verify", "evidence"]
    assert {"score-A", "score-B", "score-C", "score-D", "permit", "calculate"} <= lab.ids
    for name in SPECS:
        check_spec(pages[name], lang)
        assert {"./spec.html", "./spec-v02.html"} <= set(pages[name].links), (lang, name)
    print(f"{lang} passed: {len(pages)} pages, {CASE_COUNT} cases, {SOCKET_COUNT} + 1 index, 22 essay guides, 13/12/9/14 checklist items, "
          "6 sections of cases and questions, 11 sections in Spec v0.1 and 12 in v0.2.")


def check_spec(page, lang):
    source, count, sources = SPECS[page.name]
    assert page.sections == [f"section-{n}" for n in range(1, count + 1)]
    assert all("#" + section in page.links for section in page.sections)
    assert {urlsplit(url).netloc for url in page.sources} == sources
    # Compare the visible text with the source, ignoring only Markdown syntax, table rules and list numbers.
    suffix = "" if lang == "en" else ".zh-TW"
    path = ROOT / "spec" / f"{source}{suffix}.md"
    text = path.read_text(encoding="utf-8")
    text = text[text.index("## 1."):]
    text = re.sub(r"(?m)^(?:#+ |- |\d+\. |`{3}\w*|\| --- .*?$)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.replace("**", "").replace("*", "").replace("`", "").replace("|", "")
    assert "".join(text.split()) == "".join("".join(page.spec_text).split()), page.path


def check_math():
    # Enumerate independently. The letters stand for four classes already sorted by time.
    times = dict(zip("ABCD", ("09:00", "09:00", "13:00", "15:30")))
    lists = [p for n in range(1, 5) for p in permutations(times, n)]
    ordered = [p for p in lists if list(map(times.get, p)) == sorted(map(times.get, p))]
    full = ["".join(p) for p in ordered if len(p) == 4]
    assert (len(lists), len(ordered), full) == (64, 19, ["ABCD", "BACD"])
    assert [s for s in full if list(s) == sorted(s)] == ["ABCD"]

    def rank(score):
        rows = sorted(zip(score, times.values(), times))
        return "".join(key for _, _, key in rows[:3])

    assert rank([3, 1, 2, 1]) == "BDC" and rank([3, 1, 3, 1]) == "BDA"
    counts = Counter(rank(s) for s in product(range(1, 4), repeat=4))
    assert (sum(counts.values()), counts["ABC"], len(counts)) == (81, 15, 23)
    print("Independent calculation passed: 64 -> 19 -> 2 -> ABCD. Of 81 combinations, 66 change and 15 stay the same, with 23 distinct orders.")


def start_vectors():
    """The four vector suites are independent, so they run at the same time, alongside the site checks."""
    spec = ROOT / "spec"
    return [subprocess.Popen([sys.executable, "-B", str(spec / verifier), str(spec / name)],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for verifier, name, _, _ in VECTOR_SUITES]


def check_vectors(runs):
    results = [run.communicate()[0].strip() for run in runs]
    print("\n".join(results))
    for run, result, (_, name, cases, malformed) in zip(runs, results, VECTOR_SUITES):
        assert run.returncode == 0, (name, result)
        suite = json.loads((ROOT / "spec" / name).read_text(encoding="utf-8"))
        assert (len(suite["cases"]), len(suite.get("malformed", []))) == (cases, malformed), name
    totals = [sum(row[i] for row in VECTOR_SUITES) for i in (2, 3)]
    print(f"All test vectors passed: {totals[0]:,} positive cases and {totals[1]} malformed inputs.")


if __name__ == "__main__":
    vector_runs = start_vectors()
    check_site()
    check_math()
    check_vectors(vector_runs)
