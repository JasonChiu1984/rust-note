from driver import finish, p, url
from playwright.sync_api import expect

key = p.keyboard.press
loc = p.locator


def focus(sel):
    expect(loc(sel)).to_be_focused(timeout=1200)


def activate(sel):
    loc(sel).focus()
    key("Enter")


try:
    p.goto(url + "#e02", timeout=30000)
    focus("#content")
    activate(".skip")
    focus("#content")
    key("Tab")
    assert p.evaluate(
        'document.activeElement.matches("#content :focus-visible") && getComputedStyle(document.activeElement).outlineStyle!="none"'
    )
    for dark in (True, False):
        activate("[data-a=theme]")
        focus("[data-a=theme]")
        p.reload(timeout=30000)
        assert loc("html").evaluate('el=>el.classList.contains("dark")') == dark
        expect(loc("[data-a=theme]")).to_have_accessible_name(
            "切換淺色" if dark else "切換深色"
        )
    for action, field in [
        ("library", "[data-a=close]"),
        ("edit", "#memo"),
        ("search", "#q"),
    ]:
        selector = f"[data-a={action}]"
        activate(selector)
        focus(field)
        expect(p.get_by_role("dialog")).to_be_visible()
        key("Escape")
        focus(selector)
    print("Skip, focus ring, persisted themes, modal return OK")
    p.set_viewport_size({"width": 375, "height": 740})
    activate("#hamb")
    focus("#book")
    expect(loc("#hamb")).to_have_attribute("aria-expanded", "true")
    key("Shift+Tab")
    focus("#hamb")
    key("Shift+Tab")
    expect(loc("#topics a").last).to_be_focused()
    key("Tab")
    focus("#hamb")
    key("Tab")
    focus("#book")
    key("Escape")
    focus("#hamb")
    expect(loc("#hamb")).to_have_attribute("aria-expanded", "false")
    print("Drawer loop and Escape OK")
    key("Enter")
    focus("#book")
    key("Control+k")
    focus("#q")
    key("Escape")
    expect(loc("#modal")).not_to_be_visible()
    print(
        "Return from drawer search:",
        p.evaluate('document.activeElement.tagName+"#"+document.activeElement.id'),
    )
    assert p.evaluate(
        'document.activeElement.matches("#hamb, #side :focus, [data-a=search]") && document.activeElement.checkVisibility({visibilityProperty:true})'
    ), "Search from drawer must return to visible control"
finally:
    finish()
