from pathlib import Path
from driver import b, c, errors, finish, p, url
from playwright.sync_api import expect

root = Path(__file__).resolve().parents[2] / "interactive/harbor"
cases = {
    "c2/demo": "examples/e02.rs",
    "c2/read": "examples/e02.rs",
    "s01/rs": "atlas/examples/s01.rs",
    "s01/py": "atlas/s01/main.py",
    "s01/go": "atlas/s01/main.go",
    "s08/go": "atlas/s08/main.go",
    "s50/go": "atlas/s50/main_test.go",
    "m11/src": "src/v2.sql",
    "m01/src": "src/lib.rs",
    "m01/py": "modules/m01/main.py",
    "m01/go": "modules/m01/main.go",
    "m01/rs": "modules/m01/main.rs",
}
bad = []
try:
    for denied in (False, True):
        if denied:
            c = b.new_context()
            p = c.new_page()
            p.on("pageerror", lambda e: errors.append(str(e)))
            c.grant_permissions(["geolocation"])
        else:
            c.grant_permissions(["clipboard-write", "clipboard-read"])
        for route, fn in cases.items():
            p.goto(url + "#" + route, timeout=30000)
            expect(p.locator(".tabs [aria-current]")).to_have_attribute(
                "href", "#" + route
            )
            src = (root / fn).read_text()
            if not denied:
                p.evaluate("navigator.clipboard.writeText('v08')")
            p.get_by_role("button", name="複製程式碼").click()
            if denied:
                box = p.locator("#manual")
                expect(box).to_be_visible()
                val = box.input_value()
                assert box.evaluate(
                    "e=>e.readOnly && e===document.activeElement && !e.selectionStart && e.selectionEnd===e.value.length"
                ), route
                p.keyboard.press("Escape")
                expect(box).to_be_hidden()
            else:
                p.wait_for_function(
                    "async()=>await navigator.clipboard.readText()!=='v08'"
                )
                val = p.evaluate("navigator.clipboard.readText()")
                expect(p.locator("#msg")).to_contain_text("已複製")
            if src != val:
                bad.append(
                    (
                        route,
                        denied,
                        len(src),
                        len(val),
                        repr(src[-16:]),
                        repr(val[-16:]),
                    )
                )
            print(route, denied, len(val), val == src)
    assert not bad, bad
finally:
    finish()
