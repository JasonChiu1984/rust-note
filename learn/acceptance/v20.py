from driver import finish, p, visit


def go(key):
    p.evaluate("k=>location.hash=k", key)
    p.locator(
        '.tabs [aria-current][href="#' + key + '"]' if key != "lab" else "#qty"
    ).wait_for()


try:
    visit("c2/demo")
    for stage, word in enumerate(
        ["raw", "saved", "E0382", "push_str", "sku", "TEA-01", "Drop"]
    ):
        p.locator(f'[data-step="{stage}"]').click()
        assert word in p.inner_text("#frame"), stage
    go("s24/rs")
    assert p.text_content(".result pre") == "0:A\n1:B"
    practice = p.locator("#guess").count()
    if practice:
        for value, feedback in [
            ("", "先寫"),
            ("0:A", "少了第 2"),
            ("0:A\n1:B ", "首尾空格"),
            ("0:A\n1:B\n2:C", "第 3"),
            ("0:A\n1:B\n", "完全相符"),
        ]:
            p.fill("#guess", value)
            p.get_by_role("button", name="核對答案").click()
            assert feedback in p.inner_text(".predict [role=status]")
            assert p.is_visible(".result") == (feedback == "完全相符")
        p.fill("#guess", "0:B")
        assert not p.is_visible(".result")
        for visible in (True, False):
            p.click("[data-reveal]")
            assert p.is_visible(".result") == visible
    else:
        raise AssertionError("prediction exercise missing")
    go("s24/quiz")
    p.locator("[data-answer]").filter(has_text="usize，0").click()
    assert "從零起算" in p.inner_text("#feedback") and "1:A" in p.text_content("#page")
    go("lab")
    p.click("[data-order=hold]")
    assert "回滾" in p.inner_text("#outcome")
    p.fill("#qty", "4")
    p.click("[data-order=hold]")
    p.click("[data-order=hold]")
    assert "不再扣" in p.inner_text("#outcome")
    print(
        "c2 ownership x7, s24 output+explanation, lab rollback+retry; prediction",
        practice,
        "timeline",
        p.locator("#point").count(),
        flush=True,
    )
    if practice:
        rows = [
            [],
            ["A1000"],
            ["A1000", "B500"],
            ["A730", "B500"],
            ["A730", "B410"],
            ["A703", "B410"],
            ["A703", "B401"],
        ]
        for i, j in enumerate([0, 1, 2, 2, 4, 4, 6]):
            p.click(f'[data-seq="{i}"]')
            assert p.input_value("#point") == str(i)
            assert f"committed {i} → {j}" in p.inner_text("#trace")
            for table, n in enumerate([i, j]):
                assert p.locator("#trace table").nth(table).locator(
                    "tbody tr"
                ).all_text_contents() == (rows[n] or ["尚未收貨"])
            if i != j:
                assert f"第 {j} 筆" in p.inner_text("#trace p")
        p.press("#point", "ArrowLeft")
        assert "committed 5 → 4" in p.inner_text("#trace")
        assert "不再扣" in p.inner_text("#outcome")
        print("timeline x7 & keyboard independent of model", flush=True)
        for n in range(1, 52):
            for lang in ["py", "go", "rs"]:
                key = f"s{n:02}/{lang}"
                go(key)
                assert not p.is_visible(".result"), key
                correct = str(n - 49) if n >= 50 else p.text_content(".result pre")
                for value, expected in [
                    ("???", "再數一次" if n >= 50 else "第 1 行"),
                    (correct, "答對了" if n >= 50 else "完全相符"),
                ]:
                    p.fill("#guess", value)
                    p.locator(".predict").evaluate("(f)=>f.requestSubmit()")
                    assert expected in p.inner_text(".predict [role=status]"), (
                        key,
                        value,
                    )
                    assert p.is_visible(".result") == (value == correct), key
        print("153 prediction wrong/correct pairs")
finally:
    finish()
