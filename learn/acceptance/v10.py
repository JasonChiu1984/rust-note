from pathlib import Path
from driver import finish, hit, p, visit
import fitz, zipfile, io

base = Path(__file__).resolve().parents[2]


def get(name):
    a = p.locator('a[href="' + name + '"]').first
    assert a.is_visible(), name
    if name.endswith(".zip"):
        with p.expect_download(timeout=45000) as event:
            a.click()
        return event.value.path().read_bytes()
    with p.expect_response(a.evaluate("a=>a.href"), timeout=45000) as event:
        a.evaluate("a=>fetch(a.href).then(r=>r.arrayBuffer()).then(b=>b.byteLength)")
    res = event.value
    assert res.ok, (name, res.status)
    return res.body()


try:
    visit("c2")
    for doc, marker, kind, n in [
        ("guide", "python3 s01/main.py", "s", 51),
        ("intro", "retry_after_time_and_stock_changed", "m", 12),
    ]:
        hit("library")
        p.locator('.downloads a[href="#' + doc + '"]').click()
        reader = p.locator(".reader").filter(has_text=marker)
        reader.wait_for()
        links = reader.locator("a").evaluate_all("aa=>aa.map(a=>a.hash)")
        assert all(f"#{kind}{i:02}" in links for i in range(1, n + 1)), links
        print(doc, len(links))
    hit("library")
    assert b"cargo" in get("interactive/harbor/README.md")
    data = get("Rust-Offline.zip")
    off = zipfile.ZipFile(io.BytesIO(data))
    assert off.testzip() is None and "index.html" in off.namelist()
    p.locator('.downloads a[href="library.html"]').click()
    source_zip = get("Source.zip")
    assert off.read("Source.zip") == source_zip
    src = zipfile.ZipFile(io.BytesIO(source_zip))
    assert src.testzip() is None
    files = [
        n
        for n in off.namelist()
        if n.startswith("interactive/harbor/") and not n.endswith("/")
    ]
    assert len(files) > 189
    for file in files:
        assert (
            off.read(file)
            == src.read(file.replace("interactive/", "Harbor-Recheck/"))
            == (base / file).read_bytes()
        ), file
    print("ZIP", len(files))
    for book, count in [("main", 113), ("modules", 251), ("atlas", 214)]:
        html = book + ".html"
        source_html = get(html)
        assert len(source_html) > 200000 and off.read(html) == source_html
        pdf = "Rust-" + book + ".pdf"
        raw = get(pdf)
        assert off.read(pdf) == raw
        with fitz.open(stream=raw, filetype="pdf") as d:
            assert len(d) == count and all(page.get_text().strip() for page in d)
            print(book, len(d))
finally:
    finish()
