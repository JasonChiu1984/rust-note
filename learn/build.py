"""Rebuild the offline classroom from the three self-contained reading editions."""

from pathlib import Path
import json, re, os
from lxml import html as H
from pygments import highlight
from pygments.lexers import get_lexer_for_filename, TextLexer
from pygments.formatters import HtmlFormatter
from pygments.util import ClassNotFound

os.chdir(Path(__file__).resolve().parents[1])


def part(node):
    return H.tostring(node, encoding="unicode", method="html", with_tail=False)


def contents(nodes):
    return "".join(map(part, nodes))


data = {}
for name in ["main", "atlas", "modules"]:
    d = H.fromstring(Path(name + ".html").read_text())
    for x in d.xpath("//details[@open]"):
        del x.attrib["open"]
    for x in d.xpath('//a[@class="skip" or @class="back"]'):
        x.drop_tree()
    for x in d.xpath('//article//a[@href="#start"]'):
        x.set("href", "#library")
    for a in d.xpath("//article"):
        id = a.get("id")
        if id == "guide":
            continue
        title = a.xpath("(.//h1|.//h2)[1]")[0].text_content()
        item = {"name": title, "parts": {}}
        p = item["parts"]
        if name == "main":
            if a.find("pre") is not None:
                pre = a.find("pre")
                file = a.find('.//div[@class="bar"]').text_content().strip()
                item["file"] = file
                try:
                    lex = get_lexer_for_filename(file, stripnl=False, ensurenl=False)
                except ClassNotFound:
                    lex = TextLexer(stripnl=False, ensurenl=False)
                code = pre.text_content()
                marked = highlight(code, lex, HtmlFormatter(nowrap=True)).rstrip(
                    "\n"
                ) + "\n" * int(code.endswith("\n"))
                node = H.fromstring(
                    '<pre class="src" tabindex="0">' + marked + "</pre>"
                )
                assert node.text_content() == code
                a.replace(pre, node)
            p["read"] = contents(
                a.xpath(
                    './*[position()>2 and not(self::figure or self::footer or self::details or @class="extra")]'
                )
            )
            fig = contents(a.xpath("./figure"))
            if fig:
                p["map"] = fig
            p["quiz"] = contents(a.xpath("./details"))
        if name == "atlas":
            item["lead"] = a.find("p").text_content()
            for i, s in enumerate(a.findall("section")):
                p[["py", "go", "rs"][i]] = contents(s)
            p["compare"] = part(a.find('div[@class="insight"]'))
            exercise = a.find('div[@class="exercise"]')
            p["quiz"] = (
                "<details><summary>"
                + exercise.find("h3").text_content()
                + "</summary>"
                + contents(exercise[1:])
                + "</details>"
            )
        if name == "modules":
            item["lead"] = a.find("header/p").text_content()
            item["file"] = a.find("header/div").text_content().split("·")[-1].strip()
            for e in a.findall('div[@class="panel sheet"]'):
                p[e.get("id").split("-")[1]] = contents(e)
            p["quiz"] = ""
        data[id] = item
    if name == "atlas":
        guide = part(d.get_element_by_id("guide"))
    if name == "modules":
        intro = contents(d.xpath('//*[@id="start"]/div[@class="sheet"]'))
data["c30"]["parts"]["read"] = data["c30"]["parts"]["read"].replace(
    "依檔名逐一呼叫", "只針對 examples/e*.rs 逐一呼叫"
)
data["s18"]["parts"]["quiz"] += (
    '<p class="tip">延伸驗證　U+001C 測資中的 A 只占一個位元組。若換成「區」，Go 的 len 會算出 5 個位元組。改用 unicode/utf8 的 utf8.RuneCountInString(clean) 才能和 Rust 的 chars().count() 比較，兩者都是 3 個碼位。Python strip 會移除兩端的 U+001C，只剩 1 個碼位。</p>'
)
data["s36"]["parts"]["quiz"] += (
    '<p class="tip">兩次呼叫後再檢查原數量。Python 用 assert item.qty == 3，Go 用 if item.Qty != 3 { panic("changed") }，Rust 用 assert_eq!(item.qty, 3);。這樣即使方法回傳正確數字，也能發現意外的寫入。</p>'
)
data["s44"]["parts"]["compare"] = data["s44"]["parts"]["compare"].replace(
    "能讀取另一份檔案", "能開啟另一份檔案"
)
data["s48"]["parts"]["quiz"] = data["s48"]["parts"]["quiz"].replace(
    "Go 的單一工作先送會阻塞",
    "Go 的同一個 goroutine 先送後收，無緩衝時永遠等不到接收者，因而死鎖",
)
data["m06"]["parts"]["map"] = data["m06"]["parts"]["map"].replace(
    "明細與期限一致", "明細與 TTL 一致"
)
data["m06"]["parts"]["map"] = re.sub(
    "<svg.*?</svg>",
    Path("learn/orders.svg").read_text(),
    data["m06"]["parts"]["map"],
    count=1,
    flags=re.S,
)
data["c1"]["parts"]["read"] = data["c1"]["parts"]["read"].replace(
    "第二次 let price 遮蔽原來的字串並改成整數",
    "第二次 let price 建立同名的整數變數，遮蔽原本的字串變數",
)
for lesson in data.values():
    for k, s in lesson["parts"].items():
        lesson["parts"][k] = re.sub(r"(第\s*\d+(?:[–、]\d+)*\s*)節", r"\1課", s)
tips = Path("learn/hints.txt").read_text().splitlines()
assert len(tips) == len(data)
data["s29"]["parts"]["quiz"] = (
    data["s29"]["parts"]["quiz"]
    .replace(
        'Python　<code>"A": 0</code>　→　<code>"B": 0</code>',
        'Python　<code>"A" in stock</code>　→　<code>"B" in stock</code>',
    )
    .replace(
        'Go　<code>"A": 0</code>　→　<code>"B": 0</code>',
        'Go　<code>stock["A"]</code>　→　<code>stock["B"]</code>',
    )
    .replace('from("A")', 'contains_key("A")')
    .replace('from("B")', 'contains_key("B")')
)
data["m06"]["parts"]["map"] = (
    data["m06"]["parts"]["map"]
    .replace("第 71 行把 A 排到前面", "<br><br>第 71 行把 A 排到前面")
    .replace("db.rs 第 122 行", "<br><br>db.rs 第 122 行")
)
for lesson in data.values():
    for k, s in lesson["parts"].items():
        lesson["parts"][k] = s.replace("本節", "本課").replace(
            "第 27 和 44 節", "第 27 和 44 課"
        )
data["c15"]["parts"]["read"] = data["c15"]["parts"]["read"].replace(
    "第 28 課可在測試中暫停時間", "第 23 課的 skip_after_slow_sweep 測試可暫停時間"
)
trace = json.loads(Path("learn/trace.json").read_text())
assert [row[1]["through"] for row in trace] == [0, 1, 2, 2, 4, 4, 6]
assert all(row[1]["stock"] == trace[row[1]["through"]][0] for row in trace)
for i, usage in [
    (17, "用 Split 保留連續逗號間的空欄位"),
    (18, "用 TrimSpace 移除字串兩端的空白"),
    (19, "用 HasPrefix 比對區分大小寫的商品前綴"),
]:
    row = data["s" + str(i)]["parts"]
    row["go"] = row["go"].replace("本例用它來分割、清理與檢查字串", "本例" + usage)
data["s18"]["parts"]["quiz"] = data["s18"]["parts"]["quiz"].replace(
    "全部空白</b>", "全部空白</b>箭頭右側是兩個半形空格（U+0020）。"
)
data["s50"]["lead"] = (
    "把餘量的預期值由 7 改為 8，觀察失敗時的實際值與結束碼。先辨認哪些函式會被測試工具探索。"
)
data["s51"]["lead"] = (
    "看加法函式和它的測試如何命名與註冊。執行之後，除了結束碼，還要核對哪些測試真的被執行。"
)
for section in ("s50", "s51"):
    for language in ("py", "go", "rs"):
        body = data[section]["parts"][language]
        for old, new in [
            ("回報一項", "回報結果"),
            ("收集兩項", "收集測試"),
            ("兩個案例", "測試案例"),
            ("兩個測試函式", "測試函式"),
            ("兩個 #[test]", "標記 #[test]"),
            (
                "名稱以 test_ 開頭，此組只有一個測試。",
                "方法名以 test_ 開頭，符合預設探索規則。",
            ),
            ("兩個測試共用的受測實作", "各案例共用的受測實作"),
            ("執行兩項案例", "執行測試案例"),
            ("列出兩個名稱", "列出所有預期的名稱"),
            ("核對兩個 PASS", "核對每個案例的 PASS"),
            ("檢查兩項均通過", "確認所有項目均通過"),
        ]:
            body = body.replace(old, new)
        data[section]["parts"][language] = body
questions = [
    x.split("|")
    for x in Path("learn/questions.txt").read_text().splitlines()
    if x.strip()
]
assert len(data) == len(questions) == 110
for (id, item), row in zip(data.items(), questions):
    assert len(row) == 6 and row[0] == id, row
    item["q"] = row[1:]


def write(k, obj):
    return (
        "const "
        + k
        + "="
        + json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        + ";\n"
    )


Path("learn/content.js").write_text(
    write("lessons", data)
    + write("guide", guide)
    + write("intro", intro)
    + write("hints", dict(zip(data, tips)))
    + write("traceData", trace)
)
print(
    "lessons",
    len(data),
    "figures",
    sum(p.count("<svg") for d in data.values() for p in d["parts"].values()),
)
