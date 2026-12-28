from driver import finish, hit, p, visit
from playwright.sync_api import expect

issues = []


def check(ok, *reason):
    if not ok:
        issues.append((route, *reason))


try:
    for width, route in [
        (360, "c0/map"),
        (375, "s01/py"),
        (390, "m01/map"),
        (1280, "m01/map"),
    ]:
        p.set_viewport_size(dict(width=width, height=780))
        visit(route)
        fig = p.locator(".reader figure").first
        fig.wait_for()
        if not p.locator(".dark").count():
            hit("theme")
        check(p.locator(".dark").count(), "dark")
        check(
            p.evaluate("document.documentElement.scrollWidth<=innerWidth"), "overflow"
        )
        svg = fig.locator("svg[role=img]").first
        label = svg.get_attribute("aria-label")
        check(
            label
            and fig.evaluate("e=>getComputedStyle(e).backgroundColor")
            == "rgb(255, 255, 255)",
            "contrast or alt",
        )
        if width < 500:
            scroll = svg.locator("..")
            scroll.focus()
            p.keyboard.press("ArrowRight")
            p.wait_for_function("e=>e.scrollLeft>0", arg=scroll.element_handle())
        opener = fig.locator("[data-a=figure]")
        opener.press("Enter")
        d = p.locator("#diagram")
        d.wait_for()
        copy = d.locator("svg").first
        check(
            copy.get_attribute("aria-label") == label
            and copy.text_content() == svg.text_content(),
            "wrong svg",
            copy.evaluate("e=>e.outerHTML.slice(0,130)"),
        )
        for a, ratio in [("in", 125), ("in", 150), ("out", 125)]:
            p.locator("[data-a=" + a + "]").press("Enter")
            expect(p.locator("#scale")).to_have_text(str(ratio) + "%")
            check(
                abs(
                    copy.bounding_box()["width"]
                    - d.evaluate("e=>e.clientWidth") * ratio / 100
                )
                < 2,
                "scale",
                ratio,
            )
        d.focus()
        p.keyboard.press("ArrowRight")
        p.wait_for_function('document.querySelector("#diagram").scrollLeft>0')
        p.keyboard.press("Escape")
        expect(d).not_to_be_visible()
        print(width, route, "keyboard and zoom tested", issues[-1:])
    assert not issues, issues
finally:
    finish()
