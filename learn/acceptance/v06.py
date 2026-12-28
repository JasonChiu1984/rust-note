from driver import finish, p, visit

visit("lab")
p.locator("#qty").wait_for()
count = 0


def step(action, status="", message="", t=None, q=None, n=4, deadline=160):
    global count
    if t is not None:
        p.fill("#clock", str(t))
    if q is not None:
        p.fill("#qty", str(q))
    p.click("[data-order=" + action + "]")
    title = p.inner_text("#outcome h3")
    msg = p.inner_text("#outcome p")
    assert (status or "尚未建立訂單") in title and (
        not status or str(deadline) in title
    ), (action, title)
    assert message in msg, (action, msg, message)
    cells = p.locator("#outcome tbody td").all_text_contents()
    expected = []
    for sku, total, qty in [("A", 5, 3), ("B", 4, n)]:
        h = qty if status == "Held" else 0
        s = qty if status == "Confirmed" else 0
        expected.extend([sku, str(total - h - s), str(h), str(s)])
    assert cells == expected, (action, status, cells, expected)
    if action == "clear":
        assert (
            p.locator("#history li").count() == 0 and p.input_value("#clock") == "100"
        )
    elif "整數" not in msg:
        assert msg in p.locator("#history li").first.inner_text()
    count += 1


try:
    for a in ("confirm", "cancel", "expire"):
        step(a, message="Missing")
    step("hold", message="Shortage")
    for q in [0, 1.5, 10, ""]:
        step("hold", q=q, message="整數")
    step("hold", "Held", q=4)
    step("hold", "Held", "重送", t=140)
    step("hold", "Held", "Reused", q=2)
    step("expire", "Held", "Conflict", 159)
    step("confirm", "Held", "整數", 158)
    step("confirm", "Held", "Conflict", 160)
    step("cancel", "Held", "Conflict")
    step("hold", "Held", "重送", q=4)
    for action, status, time in [
        ("expire", "Expired", 160),
        ("cancel", "Cancelled", 159),
        ("confirm", "Confirmed", 159),
    ]:
        if action != "expire":
            step("clear")
            step("hold", "Held", q=4)
        step(action, status, t=time)
        for a in ("confirm", "cancel", "expire", "hold"):
            step(a, status, "重送" if a in (action, "hold") else "Conflict", 160)
        step("hold", status, "Reused", q=9)
    step("clear")
    step("hold", message="整數", t=10000, q=1)
    step("hold", "Held", t=9999, n=1, deadline=10059)
    step("expire", "Held", "Conflict", 10058, n=1, deadline=10059)
    step("expire", "Expired", t=10059, n=1, deadline=10059)
    print("verified", count, "steps")
finally:
    finish()
