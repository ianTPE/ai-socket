"""離線檢查預覽路由、頁面連結、導讀與實驗數字。只用 Python 標準函式庫。"""

from collections import Counter
from html.parser import HTMLParser
from http.client import HTTPResponse
from io import BytesIO
from itertools import permutations, product
from runpy import run_path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree
from preview import FILES, PAGES, PREFIX, ROOT, Preview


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
        self.path = path
        self.feed(get(path).read().decode())
        self.close()
        assert not self.stack, (path, self.stack)
        assert self.tags.count("h1") == 1
        assert set(self.labels) <= self.ids, (path, self.labels)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append(tag)
        if tag not in ("img", "meta", "link", "input", "br", "hr"):
            self.stack.append(tag)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, (self.path, attrs["id"])
            self.ids.add(attrs["id"])
        for attr in ("aria-labelledby", "for", "aria-controls"):
            self.labels.extend(attrs.get(attr, "").split())
        if tag == "section" and attrs.get("class") == "lesson":
            self.lesson = attrs["id"]
        if tag == "input":
            self.inputs[attrs.get("id") or attrs.get("value")] = attrs["type"]
        if tag == "a" and attrs["href"].startswith("https://"):
            # 外部資料只作為讀者可點選的來源。所有載入的資產仍須在站內。
            url = urlsplit(attrs["href"])
            assert url.netloc in {"about.fb.com", "muse.ai", "support.google.com"} and url.path, url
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
        assert self.stack.pop() == tag, (self.path, tag, self.stack)
        if tag == "section":
            self.lesson = None


def check_site():
    assert (ROOT / ".nojekyll").is_file()
    for path in ("/", PREFIX.rstrip("/")):
        assert get(path, 302).getheader("Location") == PREFIX
    for path in ("/lab.html", PREFIX + "missing.html", PREFIX + "../index.html"):
        get(path, 404)
    assert get(PREFIX).read() == get(PREFIX + "index.html").read()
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
            assert get(dest.path).read(), url
            referenced.add(dest.path)
            if dest.fragment:
                assert dest.fragment in pages[dest.path].ids, (page.path, url)
                anchors += 1
            links += 1
    assert referenced == {PREFIX + name for name in FILES}
    home, course = pages[PREFIX + "index.html"], pages[PREFIX + "learn.html"]
    for n in range(1, 10):
        assert f"./learn.html#lesson-{n}" in home.links
        assert f"#lesson-{n}" in course.links
    assert course.examples == {f"lesson-{n}" for n in range(1, 10)}
    assert {"start", "after", "more", "yours", "theirs", "verdict", "preference", "offered", "match", "instructions"} <= course.ids
    assert all(course.inputs[key] == "checkbox" for key in ("draft", "disclose"))
    assert all(course.inputs[key] == "radio" for key in ("filter", "suggest", "skip"))
    assert "./questions.html#cases" in home.links and "./questions.html#cases" in course.links
    print("九堂課都有直達連結與產品來源。第一課兩個選擇、第五課三種選法、第九課回顧皆存在。")
    essays = pages[PREFIX + "essays.html"]
    assert essays.tags.count("article") == 22
    for n in range(1, 23):
        assert essays.links.count(f"#essay-{n:02}") >= 2, n
    assert pages[PREFIX + "framework.html"].groups == [13, 12, 9, 14]
    print(f"{len(pages)} 頁、{links} 處站內連結與資產引用，含 {anchors} 個錨點連結，全部通過。")
    print(f"{sum(len(page.sources) for page in pages.values())} 處外部引用只檢查網址，不連線。")
    print("22 篇導讀可定位，四個面向各有 13、12、9、14 項。")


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
