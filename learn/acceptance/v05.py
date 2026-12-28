from driver import c, errors, finish, hit, p, url, visit
from playwright.sync_api import expect


def click(t, a):
    t.locator('[data-a="' + a + '"]').click()


def edit(t, s):
    click(t, "edit")
    t.locator("#memo").fill(s)


def export():
    with p.expect_download() as d:
        hit("export")
    assert d.value.suggested_filename.endswith(".txt")
    return d.value.path().read_text()


def memo(k):
    return p.locator(f'.notes a[href="#{k}"] p')


def read(t):
    return t.evaluate("JSON.parse(localStorage.getItem('harbor-study-v1'))")


try:
    visit("c2")
    q = c.new_page()
    q.on("pageerror", lambda e: errors.append(str(e)))
    q.goto(url + "#c3", timeout=30000)
    a = "測試 <i> & 🚢\n  兩行"
    z = "跨分頁測試"
    expect(q.locator("#topics [aria-current]")).to_have_attribute("href", "#c3")
    edit(p, a)
    edit(q, z)
    hit("save")
    click(q, "save")
    hit("favorite")
    p.locator('nav a[href="#notes"]').click()
    expect(memo("c3")).to_have_text(z)
    p.reload()
    assert memo("c2").text_content() == a and memo("c3").text_content() == z
    doc = export()
    print(doc)
    assert a in doc and z in doc and "收藏" in doc
    edit(q, "")
    click(q, "save")
    expect(memo("c3")).to_have_count(0)
    assert z not in export()
    memo("c2").click()
    hit("favorite")
    pressed = p.locator("[data-a=favorite]").get_attribute("aria-pressed")
    print("unstar", pressed, read(p))
    assert not read(p)["fav"].get("c2")
    q.goto(url + "#c2", timeout=30000)
    expect(q.locator("#topics [aria-current]")).to_have_attribute("href", "#c2")
    edit(p, "本機草稿")
    edit(q, "其他分頁剛儲存的版本")
    click(q, "save")
    expect(p.locator("#memo")).to_have_value("本機草稿")
    hit("save")
    print("conflict", read(q), p.locator("#msg").text_content())
    assert "其他分頁剛儲存的版本" in str(read(q)), "concurrent edit silently lost"
    assert pressed == "false"
    expect(p.locator("#conflict pre")).to_have_text("其他分頁剛儲存的版本")
    expect(p.locator("#memo")).to_have_value("本機草稿")
    merge_btn = p.locator("[data-a=merge]")
    cap = 12000 - len("其他分頁剛儲存的版本") - 2
    for draft, enabled in [
        ("   ", False),
        ("甲" * (cap + 1), False),
        ("甲" * cap, True),
        ("本機草稿補充", True),
    ]:
        p.locator("#memo").fill(draft)
        assert merge_btn.is_enabled() == enabled
    print("merge validations passed")
    hit("merge")
    merged = p.locator("#memo").input_value()
    print("merged", repr(merged))
    hit("save")
    assert read(p)["notes"]["c2"] == merged
    edit(p, "忽略這版")
    edit(q, "讀入此版")
    click(q, "save")
    hit("save")
    hit("keep")
    expect(p.locator("#memo")).to_have_value("讀入此版")
    hit("save")
    assert read(p)["notes"]["c2"] == "讀入此版"
    assert merged == "其他分頁剛儲存的版本\n\n本機草稿補充", (
        "merge discarded latest draft edits"
    )
finally:
    finish()
