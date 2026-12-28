from driver import finish, p, url

sets = {
    "c": [f"c{i}" for i in range(47)],
    "s": [f"s{i:02}" for i in range(1, 52)],
    "m": [f"m{i:02}" for i in range(1, 13)],
}
names = {}


def check(k):
    p.locator(f'#topics a[aria-current][href="#{k}"]').wait_for()
    assert p.locator("#book").input_value() == k[0]
    assert p.locator(".wrap h1").text_content().startswith(names[k]), k
    assert p.locator("#topics [aria-current]").evaluate(
        "(a)=>{let x=a.getBoundingClientRect(),y=a.parentElement.getBoundingClientRect();return x.top>=y.top-1 && x.bottom<=y.bottom+1}"
    ), k


try:
    p.goto(url, timeout=30000)
    for key, keys in sets.items():
        p.select_option("#book", key)
        links = p.locator("#topics a").evaluate_all(
            "as=>as.map(a=>[a.hash.slice(1),a.childNodes[1].textContent])"
        )
        assert [x[0] for x in links] == keys
        names.update(links)
        assert int(p.locator(".progress progress").get_attribute("max")) == len(keys)
        k = keys[-1]
        p.locator(f'#topics [href="#{k}"]').click()
        check(k)
        p.reload(timeout=30000)
        check(k)
        print(key, len(keys), "reload ok")
    for k, n in [
        ("c0", "c1"),
        ("c46", "s01"),
        ("s01", "s02"),
        ("s51", "m01"),
        ("m01", "m02"),
        ("m11", "m12"),
    ]:
        p.goto(url + "#" + k + "/quiz", timeout=30000)
        check(k)
        p.locator(f'.end a[href="#{n}"]').click()
        check(n)
        p.locator(f'.end a[href="#{k}"]').click()
        check(k)
        print(k, n, "round trip ok")
    p.goto(url + "#s01/quiz", timeout=30000)
    check("s01")
    p.locator('.tabs [aria-current][href="#s01/quiz"]').wait_for()
    p.select_option("#book", "m")
    if p.locator(".tabs [aria-current]").get_attribute("href") == "#s01/quiz":
        p.locator('[data-answer="1"]').click()
        link = p.locator("#feedback a").get_attribute("href")
        p.locator("#feedback a").click()
        p.wait_for_url(url + link)
        p.wait_for_function(
            "()=>document.querySelector('.tabs [aria-current]').hash!=='#s01/quiz'"
        )
        active = p.locator(".tabs [aria-current]").get_attribute("href")
        assert active == "#s01/rs" and link == active, (link, active)
finally:
    finish()
