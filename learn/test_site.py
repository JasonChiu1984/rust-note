from playwright.sync_api import sync_playwright
from pathlib import Path
import os, threading, http.server
import shutil, sys, json

os.chdir(Path(__file__).resolve().parents[1])


class Silent(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if not self.path.startswith("/rust-note/"):
            self.send_error(404)
            return
        self.path = self.path[len("/rust-note") :]
        super().do_GET()

    def log_message(self, *x):
        pass


s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Silent)
threading.Thread(target=s.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{s.server_port}/rust-note/"
pw = sync_playwright().start()
live = "--live" in sys.argv
if live:
    url = "https://jasonchiu1984.github.io/rust-note/"
b = pw.chromium.launch(
    executable_path=shutil.which("chromium"), args=[] if live else ["--no-proxy-server"]
)
p = b.new_context(viewport={"width": 1440, "height": 980}).new_page()
errors = []
p.on("pageerror", lambda e: (print(e), errors.append(str(e))))
p.set_default_timeout(4000)
p.goto(url, timeout=45000)

p.set_default_timeout(10000)
p.set_default_navigation_timeout(45000)


def visit(s):
    p.goto(url + "#" + s)
    p.wait_for_timeout(120)


def hit(a):
    p.locator('[data-a="' + a + '"]').first.click()


def order(a):
    p.locator('[data-order="' + a + '"]').click()


def see(s):
    assert s in p.locator("#outcome").inner_text(), p.locator("#outcome").inner_text()


def clock(t):
    p.fill("#clock", str(t))


def qty(n):
    p.fill("#qty", str(n))


visit("content")
p.wait_for_selector(".demo")
for expected in ["raw", "name", "name", "sku", "sku", "—"]:
    hit("next")
    assert p.locator(".parcel").text_content().endswith(expected), p.locator(
        ".parcel"
    ).text_content()
hit("next")
p.locator(".quiz button").filter(has_text="raw、sku").click()
assert "第 8 行" in p.inner_text("#feedback")
p.locator(".quiz button").filter(has_text="sku、count、saved").click()
assert "答對了" in p.inner_text("#feedback")
print("deep link, trace, quiz pass")
hit("edit")
p.fill("#memo", "<b>note</b>")
hit("save")
hit("favorite")
x = p.context.new_page()
x.goto(url + "#s01")
x.locator("[data-a=edit]").click()
x.fill("#memo", "other")
x.locator("[data-a=save]").click()
visit("notes")
assert "other" in p.inner_text("#content") and "<b>note</b>" in p.inner_text("#content")
x.close()
print("notes persistence pass")
hit("search")
p.fill("#q", "hold")
p.locator('#results a[href="#m06/src"]').click()
p.wait_for_selector("#page mark")
assert "hold" in p.inner_text("#page mark").lower()
assert "hold" not in p.url
visit("m06/compare")
p.locator("button.pick").filter(has_text="5").click()
assert p.inner_text(".predicted") == "shortage 5 4"
visit("m06/src/m06-src-124")
assert (
    p.locator("#m06-src-124").is_in_viewport()
    if hasattr(p.locator("#m06-src-124"), "is_in_viewport")
    else p.locator("#m06-src-124").bounding_box()["y"] < 970
)
print("search and module navigation pass")
visit("lab")
order("hold")
see("Shortage")
qty(4)
order("hold")
see("Held")
order("hold")
see("原單重送")
qty(2)
order("hold")
see("Reused")
clock(160)
order("confirm")
see("Conflict")
order("expire")
see("Expired")
order("clear")
qty(4)
clock(9999)
order("hold")
clock(10059)
order("expire")
see("Expired")
order("clear")
qty(4)
order("hold")
clock(159)
order("confirm")
clock(160)
order("confirm")
see("原動作重送")
rows = json.loads(Path("learn/trace.json").read_text())
for i, (each, report) in enumerate(rows):
    p.click('[data-seq="' + str(i) + '"]')
    assert p.locator("#seq").text_content() == str(i) + " / 6"
    assert p.locator("#trace h3").last.text_content() == "committed " + str(
        i
    ) + " → " + str(report["through"])
    for table, expected in zip(
        p.locator("#trace table").all(), [each, report["stock"]]
    ):
        values = table.locator("tbody td,tbody th").all_text_contents()
        assert values == (
            [str(r[k]) for r in expected for k in ["sku", "available", "held", "sold"]]
            or ["尚未收貨"]
        )
print("lab and seven transaction boundaries pass")
p.set_viewport_size({"width": 360, "height": 820})
hit("menu")
assert p.locator("#content").evaluate("e=>e.inert")
p.select_option("#book", "m")
p.click('#topics a[href="#m06"]')
p.wait_for_selector(".reader figure")
hit("figure")
p.wait_for_selector("#diagram svg")
assert p.locator("#diagram svg[role=img]").get_attribute("aria-label") == p.locator(
    "figure svg[role=img]"
).first.get_attribute("aria-label")
w = p.locator("#diagram svg").bounding_box()["width"]
hit("out")
assert abs(p.locator("#diagram svg").bounding_box()["width"] - w * 0.75) < 1
hit("close")
hit("theme")
assert p.locator("html").evaluate("x=>x.classList.contains('dark')")
p.reload(timeout=45000)
assert p.locator("html").evaluate("x=>x.classList.contains('dark')")
print("mobile menu, zoom, dark mode pass", errors)
assert not errors
p.evaluate("localStorage.clear()")
p.goto(url, timeout=45000)
p.reload(timeout=45000)
visit("s02/rs")
p.locator(".skip").focus()
p.keyboard.press("Enter")
assert (
    p.url.endswith("#s02/rs") and p.evaluate("document.activeElement.id") == "content"
)
p.goto(url + "#c2")
p.wait_for_selector(".demo")


for w in [360, 1280]:
    p.set_viewport_size({"width": w, "height": 880})
    results = p.evaluate("""() => {
 let results={predictions:0,views:0,quiz:0,figures:0,cases:0,issues:[],links:[]}
 for(let id of ids){
  current=id;book=id[0];mode='lesson'
  for(let t in lessons[id].parts){
    try{
    lesson(t);enhance();results.views++
    if(document.documentElement.scrollWidth>innerWidth+1)results.issues.push([id,t,'overflow',document.documentElement.scrollWidth])
    const figures=$$('.reader figure svg:not([aria-hidden])')
    if(figures.some(x=>x.getBoundingClientRect().width===0))results.issues.push([id,t,'missing figure'])
    for (const svg of figures) {
      svg.closest('figure').querySelector('[data-a=figure]').click()
      const copy=$('#diagram svg[role=img]')
      if(!copy||copy.textContent!==svg.textContent||copy.getAttribute('aria-label')!==svg.getAttribute('aria-label')||copy.getAttribute('viewBox')!==svg.getAttribute('viewBox'))throw Error('expanded diagram mismatch')
      closeDialog()
    }
    results.figures+=figures.length
    for(let a of $$('.reader a[href^="#"]')){
      const [k,g,l]=a.hash.slice(1).split('/')
      if(!lessons[k]&&!['guide','intro'].includes(k)||g&&!(g in lessons[k].parts)||l&&!lessons[k].parts[g].includes('id="'+l+'"'))results.links.push([id,a.hash])
    }
    if(book==='s'&&['go','py','rs'].includes(t)){
      const guess=$('#guess'), form=$('.predict'),answer=$('#modelAnswer')
      if(!answer.hidden)throw Error('output spoiler')
      guess.value='incorrect'
      form.requestSubmit()
      if(!answer.hidden||!form.querySelector('[role=status]').textContent)throw Error('incorrect prediction')
      const value=answer.querySelector('pre')?.textContent
      guess.value=(Number(id.slice(1))>=50?String(Number(id.slice(1))-49):value)+String.fromCharCode(10)
      form.requestSubmit()
      if(answer.hidden)throw Error('correct prediction')
      const reveal=$('[data-reveal]')
      reveal.click()
      if(!answer.hidden)throw Error('toggle prediction')
      reveal.click()
      if(answer.hidden)throw Error('reveal output')
      results.predictions++
    }
    if(t==='quiz'){
      const answers=$$('[data-answer]')
      const correct=answers.find(x=>x.textContent.slice(1)===lessons[id].q[1])
      answers.find(a=>a!==correct).click()
      if(!state.wrong[id]||state.done[id])throw Error('incorrect retry')
      correct.click()
      if(!state.done[id]||state.wrong[id])throw Error('correct')
      results.quiz++
    }
    if(t==='compare'&&book==='m'){
     for(let b of $$('.pick')){
       b.click()
       if($('.predicted').textContent!==b.parentNode.nextElementSibling.textContent||$$('[data-command]').length!==3)throw Error('case')
       results.cases++
     }
    }
    }catch(e){results.issues.push([id,t,e.toString()])}
  }
 }
 return results
}""")
    print(w, results, flush=True)
    assert results == dict(
        predictions=153, views=491, quiz=110, figures=494, cases=66, issues=[], links=[]
    )
assert not errors, errors
b.close()

s.shutdown()
pw.stop()
