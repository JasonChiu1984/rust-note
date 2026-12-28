from driver import finish, p, url
from playwright.sync_api import expect


def load(k):
    p.goto(url + "#" + k + "/quiz", timeout=30000)
    expect(p.locator(".tabs [aria-current]")).to_have_attribute(
        "href", "#" + k + "/quiz"
    )


def answer(n):
    expect(p.locator("[data-answer]")).to_have_count(3)
    ans = p.evaluate("lessons[current].q")
    buttons = p.locator("[data-answer]")
    texts = [t[1:] for t in buttons.all_text_contents()]
    assert sorted(texts) == sorted(ans[1:4])
    buttons.nth(texts.index(ans[n])).click()
    return ans[4]


def progress(n):
    expect(p.locator("progress")).to_have_attribute("value", str(n))


def records():
    p.locator('#head [href="#notes"]').click()
    p.locator("section.notes").first.wait_for()


try:
    load("c2")
    progress(0)
    answer(2)
    feedback = p.locator("#feedback")
    expect(feedback).to_contain_text(p.evaluate("hints.c2"))
    feedback.locator("a").click()
    expect(p.locator(".tabs [aria-current]")).to_have_attribute("href", "#c2/read")
    p.locator('.tabs [href="#c2/quiz"]').click()
    expect(feedback).to_contain_text(answer(3))
    progress(0)
    p.locator('.end [href="#c3"]').click()
    p.locator('.tabs [href="#c3/quiz"]').click()
    expect(feedback).to_contain_text(answer(1))
    answer(1)
    progress(1)
    records()
    p.reload()
    p.locator('section.notes [href="#c2/quiz"]').click()
    answer(1)
    progress(2)
    records()
    assert p.locator('section.notes [href="#c2/quiz"]').count() == 0
    assert (
        p.locator('section.notes [href="#c2"],section.notes [href="#c3"]').count() == 2
    )
    print("retry, progress, persisted wrong list OK", flush=True)
    load("m01")
    progress(0)
    p.locator("#book").select_option("c")
    progress(2)
    answer(2)
    print(
        "hint",
        feedback.inner_text(),
        feedback.locator("a").get_attribute("href"),
        flush=True,
    )
    feedback.locator("a").click()
    expect(p.locator(".tabs [aria-current]")).to_have_attribute("href", "#m01/src")
finally:
    finish()
