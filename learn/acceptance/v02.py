from driver import finish, p, visit
from playwright.sync_api import expect
import re

q = p.locator("#q")
links = p.locator("#results a")


def open_search(key="Control+k"):
    p.keyboard.press(key)
    expect(q).to_be_focused()


def check(term, route, enter=False):
    open_search()
    q.fill(term)
    a = p.locator(f'#results a[href="#{route}"]')
    expect(a).to_have_count(1)
    if enter:
        expect(links.first).to_have_attribute("href", "#" + route)
        q.press("Enter")
    else:
        a.click()
    expect(p.locator(".tabs [aria-current]")).to_have_attribute("href", "#" + route)
    expect(q).to_be_hidden()
    marks = p.locator("#page mark")
    print(term, route, marks.all_text_contents())
    expect(marks.first).to_be_in_viewport()
    expect(marks.first).to_be_focused()
    assert (
        re.sub(r"\s+", " ", "".join(marks.all_text_contents())).lower()
        == term.strip().lower()
    )


try:
    visit("c0")
    open_search("Meta+k")
    expect(links).to_have_count(110)
    q.fill("hAsHmAp")
    books = {a[1] for a in links.evaluate_all("as=>as.map(a=>a.hash)")}
    print("HashMap", books, links.count())
    assert books == set("csm")
    q.fill("RustNoResult07282026")
    expect(links).to_have_count(0)
    expect(p.locator("#matches")).to_contain_text("查無")
    q.press("Enter")
    expect(q).to_be_visible()
    q.fill("")
    q.press("Escape")
    expect(q).to_be_hidden()
    check("  FN label(mut name: String)  ", "c2/read", True)
    check("Final[int]", "s01/py")
    check("使用了已移動的值", "c2/quiz")
    check("harbor::db::Store", "m01/errors")
    check("fn main() { let raw", "c2/read")
finally:
    finish()
