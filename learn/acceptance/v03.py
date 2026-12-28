from pathlib import Path
from driver import finish, hit, p, visit
from playwright.sync_api import expect

source = (
    (Path(__file__).resolve().parents[2] / "interactive/harbor/examples/e02.rs")
    .read_text()
    .splitlines()
)
L = p.locator


def stage(i):
    n = [6, 8, 9, 2, 3, 12, 13][i]
    owner = ["raw", "raw", "name", "name", "sku", "sku", "—"][i]
    value = ["TEA"] * 3 + ["TEA-01"] * 3 + [""]
    expect(L("#stepLabel")).to_have_text(f"{i + 1} / 7")
    expect(L(".demo .sourceLine.active")).to_have_attribute("data-n", str(n))
    expect(L("[data-step][aria-pressed=true]")).to_have_attribute("data-step", str(i))
    expect(L("#frame svg")).to_have_attribute(
        "aria-label", f"{owner} 擁有字串 {value[i]}" if i < 6 else "緩衝區已釋放"
    )
    assert L("#frame svg text").all_text_contents() == [value[i], owner]
    assert L("[data-a=prev]").is_disabled() == (i == 0)
    assert ["配置", "u32", "E0382", "容量", "尾端表達式", "借用", "釋放"][i] in L(
        "#frame p"
    ).inner_text()


def size(sel):
    return L(sel).evaluate(
        "(e)=>[e.clientWidth,parseFloat(getComputedStyle(e).fontSize)]"
    )


try:
    visit("c2/demo")
    expect(L("[data-step]")).to_have_count(7)
    assert L(".demo .sourceLine").all_text_contents() == source
    for i in range(7):
        if i:
            hit("next")
        stage(i)
        print(L("#frame .caption").inner_text())
    for i in range(5, -1, -1):
        hit("prev")
        stage(i)
    for i in [4, 0, 6, 1, 3, 5, 2]:
        L(f'[data-step="{i}"]').click()
        stage(i)
    original = size(".demo pre")
    hit("full")
    expect(L("#modal")).to_be_visible()
    assert L("#modal .sourceLine").all_text_contents() == source
    expect(L("#modal .sourceLine.active")).to_have_attribute("data-n", "9")
    expanded = size("#modal pre")
    print("width and font", original, expanded)
    assert expanded[0] > original[0]
    assert expanded[1] > original[1], (original, expanded)
    p.keyboard.press("Escape")
    expect(L("#modal")).to_be_hidden()
    stage(2)
    hit("reset")
    stage(0)
    L('[data-step="6"]').click()
    hit("next")
    expect(L(".quiz")).to_be_visible()
    L('.tabs a[href="#c2/demo"]').click()
    stage(6)
    L(".after summary").click()
    expect(L(".after details p")).to_contain_text("label(raw.clone())")
finally:
    finish()
