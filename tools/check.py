"""離線檢查預覽路由、頁面連結、導讀與實驗數字。只用 Python 標準函式庫。"""

from collections import Counter
from html.parser import HTMLParser
from http.client import HTTPResponse
from io import BytesIO
from itertools import permutations, product
import re
from runpy import run_path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree
from preview import FILES, PAGES, PREFIX, ROOT, SITE_PAGES, Preview


LANGUAGES = {"": "en", "zh-tw/": "zh-Hant-TW"}
PRODUCT_SOURCES = {"about.fb.com", "muse.ai", "support.google.com"}
SPEC_SOURCES = {"datatracker.ietf.org", "agentliaisonprotocol.org", "github.com"}


class Request:
    """將同一份 HTTP 處理器的輸入與輸出都留在記憶體中。"""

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
        self.sources = []
        self.inputs = {}
        self.examples = set()
        self.lesson = None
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
        self.feed(get(path).read().decode())
        self.close()
        assert not self.stack, (path, self.stack)
        for tag in ("html", "head", "title", "body", "main", "nav", "h1"):
            assert self.tags.count(tag) == 1, (path, tag)
        assert set(self.labels) <= self.ids, (path, self.labels)

    def handle_data(self, data):
        if "section" in self.stack and self.path.endswith("/spec.html"):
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
        if tag == "section" and attrs.get("class") == "lesson":
            self.lesson = attrs["id"]
        if tag == "a" and "nav" in self.stack:
            self.nav.append(attrs["href"])
            if attrs.get("aria-current") == "page":
                self.current.append(attrs["href"])
        if tag == "a" and "lang-switch" in attrs.get("class", "").split():
            self.switches.append((attrs["href"], attrs["lang"], attrs["hreflang"]))
        if tag == "input":
            self.inputs[attrs.get("id") or attrs.get("value")] = attrs["type"]
        if tag == "a" and attrs["href"].startswith("https://"):
            # 外部資料只作為讀者可點選的來源。所有載入的資產仍須在站內。
            url = urlsplit(attrs["href"])
            allowed = SPEC_SOURCES if self.path.endswith("/spec.html") else PRODUCT_SOURCES
            assert url.netloc in allowed and url.path, url
            self.sources.append(attrs["href"])
            if self.lesson:
                self.examples.add(self.lesson)
        elif tag in ("a", "link"):
            self.links.append(attrs["href"])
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
        if tag == "section":
            self.lesson = None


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
            assert page.nav == ["./" + item for item in SITE_PAGES], page.path
            assert page.current == ["./" + name], page.path
        check_edition(localized, lang)
    print(f"{len(pages)} 頁、{links} 處站內連結與資產引用，含 {anchors} 個錨點連結，全部通過。")
    print(f"{sum(len(page.sources) for page in pages.values())} 處外部引用只檢查網址，不連線。")


def check_edition(pages, lang):
    home, course = pages["index.html"], pages["learn.html"]
    assert course.sections == [f"lesson-{n}" for n in range(1, 10)]
    for n in range(1, 10):
        assert f"./learn.html#lesson-{n}" in home.links
        assert f"#lesson-{n}" in course.links
    assert course.examples == {f"lesson-{n}" for n in range(1, 10)}
    assert {"start", "after", "more", "yours", "theirs", "verdict", "preference", "offered", "match", "instructions"} <= course.ids
    assert all(course.inputs[key] == "checkbox" for key in ("draft", "disclose"))
    assert all(course.inputs[key] == "radio" for key in ("filter", "suggest", "skip"))
    assert "./questions.html#cases" in home.links and "./questions.html#cases" in course.links
    essays = pages["essays.html"]
    assert essays.sections == ["part-1", "part-2", "part-3"] and "contents" in essays.ids
    assert essays.tags.count("article") == 22
    for n in range(1, 23):
        assert essays.links.count(f"#essay-{n:02}") >= 2, n
    assert pages["framework.html"].groups == [13, 12, 9, 14]
    assert pages["framework.html"].sections == [
        "blueprint", "sockets", "adoption", "architecture", "loyalty", "portability", "rating", "dimensions", "lifecycle", "limits"]
    assert pages["questions.html"].sections == [
        "cases", "first", "derived", "learning", "inference", "others", "loyalty-test"]
    lab = pages["lab.html"]
    assert lab.sections == ["lists", "ranking", "verify", "evidence"]
    assert {"score-A", "score-B", "score-C", "score-D", "permit", "calculate"} <= lab.ids
    check_spec(pages["spec.html"], lang)
    print(f"{lang} 通過。7 頁、9 堂課、22 篇導讀、13/12/9/14 項檢查、7 節未解問題、11 節規格。")


def check_spec(page, lang):
    assert page.sections == [f"section-{n}" for n in range(1, 12)]
    assert all("#" + section in page.links for section in page.sections)
    assert {urlsplit(url).netloc for url in page.sources} == SPEC_SOURCES
    # 對照正文的可見文字。只略過 Markdown 格式、表格分隔線與清單編號。
    suffix = "" if lang == "en" else ".zh-TW"
    path = ROOT / "spec" / f"ai-socket-evidence-verification-v0.1{suffix}.md"
    text = path.read_text(encoding="utf-8")
    text = text[text.index("## 1."):]
    text = re.sub(r"(?m)^(?:#+ |- |\d+\. |`{3}\w*|\| --- .*?$)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.replace("**", "").replace("*", "").replace("`", "").replace("|", "")
    assert "".join(text.split()) == "".join("".join(page.spec_text).split()), page.path


def check_math():
    # 獨立枚舉，以代號代表已按時間排序的四堂課。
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
    print("獨立驗算通過。64 → 19 → 2 → ABCD。81 組中 66 組改變、15 組相同，共 23 種。")


if __name__ == "__main__":
    check_site()
    check_math()
    run_path(str(ROOT / "spec" / "verify.py"))["verify_suite"]()
