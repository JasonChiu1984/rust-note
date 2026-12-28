from pathlib import Path
from driver import finish, p, visit
import json

base = Path(__file__).resolve().parents[2] / "interactive/harbor/modules"
cases = json.loads((base / "cases.json").read_text())
assert len(cases) == 12 and sum(map(len, cases.values())) == 66
lines = jumps = 0
for (m, tests), ch in zip(cases.items(), [*range(16, 26), 42, 43], strict=True):
    visit(f"c{ch}")
    p.locator(f'#page>a[href="#{m}/src"]').click()
    for t in ["src", "py", "go", "rs"]:
        if t != "src":
            p.locator(f'.tabs a[href="#{m}/compare"]').click()
            p.locator(f'.reader .actions a[href="#{m}/{t}"]').click()
        file = p.locator(f"#{m}-{t}-lines").get_attribute("data-file")
        code = (base / file).read_text().splitlines()
        rows = p.locator(".listing .row").evaluate_all(
            """rs=>rs.map(r=>[r.id,r.querySelector('a').hash,r.querySelector('code').textContent])"""
        )
        for i, (row, source) in enumerate(zip(rows, code, strict=True), 1):
            target = f"{m}-{t}-{i}"
            assert (
                row[:2] == [target, f"#{m}/{t}/{target}"]
                and row[2].replace("\xa0", " ") == (source or " ")
                or (not source and row == [target, f"#{m}/{t}/{target}", ""])
            ), row
            lines += 1
        links = p.locator(".anchors a") if t == "src" else p.locator(".line-index").last
        for link in links.all():
            num = link.text_content().split("–")[0]
            link.click()
            p.locator(f"#{m}-{t}-{num}.lit").wait_for()
            jumps += 1
    p.locator(f'.tabs a[href="#{m}/compare"]').click()
    picks = p.locator(".reader .pick")
    picks.first.wait_for()
    assert picks.all_text_contents() == [a for a, _, _ in tests]
    for pick, (arg, result, _) in zip(picks.all(), tests, strict=True):
        pick.click()
        assert p.locator("tr.lit .pick").all_text_contents() == [arg]
        assert p.locator(".predicted").text_content() == result
        assert p.locator(".cmd [data-command]").all_text_contents() == [
            f"python3 {m}/main.py {arg}",
            f"go run -buildvcs=false -mod=readonly ./{m} {arg}",
            f"cargo run --locked --quiet --bin {m} -- {arg}",
        ]
    print(m, lines, jumps, flush=True)
finish()
