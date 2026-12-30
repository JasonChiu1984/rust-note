"""Reproducible browser fault injection. No remote compiler, CDN or token needed."""

import http.server
import shutil
import threading
from functools import partial
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def check(p, site):
    p.goto(site)
    p.evaluate("""
    () => {
      // Accelerate I/O deadlines, keeping backoff and UI ordering observable.
      window.WebSocket=undefined
      const timer = window.setTimeout.bind(window)
      window.setTimeout = (fn, ms,...args) =>
        timer(fn,ms===25000||ms===90000?200:ms,...args)
      window.reset = mode => {
        window.probe={mode, builds:[],jobs:[],compiles:0,gets:0}
      }
      window.fetch=async (url, opts)=>{
        const u=new URL(url,location.href)
        const hang=()=>new Promise((_,reject)=>opts.signal.addEventListener(
          'abort',()=>reject(opts.signal.reason),{once:true}))
        if(u.pathname.startsWith('/build/')){
          probe.builds.push(u.host)
          if(probe.mode==='unavailable')return new Response('',{status:503})
          if(probe.builds.length===1)return hang()
          return new Response('data: null\\n\\ndata: '+JSON.stringify({
            phase:'ready',url:'https://gesis.mybinder.org/user/probe/',token:'example'
          })+'\\n\\n')
        }
        if(u.pathname.includes('/api/harbor/')){
          probe.jobs.push([opts.method,u.pathname])
          if(opts.method==='POST')throw TypeError('Failed to fetch')
          if(opts.method==='GET'){
            if(++probe.gets===1)return new Response('',{status:503})
            return Response.json({ok:true,out:'resumed'})
          }
          return Response.json({running:false})
        }
        if(u.host==='play.rust-lang.org'){
          probe.compiles++
          return Response.json({success:true,stdout:'native fallback',stderr:''})
        }
        if(u.host==='play.golang.org'){
          probe.compiles++
          if(probe.mode==='syntax')return Response.json({Errors:'prog.go:2:3: undefined: missing'})
          if(probe.mode==='rate')return new Response('',{status:429,headers:{'Retry-After':'20'}})
          if(probe.compiles===1)return hang()
          return Response.json({Errors:'',Events:[{Message:'recovered'}]})
        }
        throw Error('Unexpected request')
      }
      reset('timeout')
      Studio.open('s01go')
    }""")

    def run():
        p.click("#execute")
        p.wait_for_selector("#execute:enabled", timeout=12000)
        assert p.get_attribute("#terminal", "aria-busy") == "false"
        return p.evaluate("probe")

    assert run()["compiles"] == 2 and p.inner_text("#stdout") == "recovered"
    p.evaluate("reset('syntax')")
    assert run()["compiles"] == 1 and "missing" in p.inner_text(".diagnosis p")
    assert p.is_hidden("#useBinder")
    p.evaluate("reset('rate')")
    assert run()["compiles"] == 1 and "20 秒" in p.inner_text("#runStatus")
    assert p.is_visible("#useBinder") and not p.evaluate("probe.builds")
    p.evaluate("reset('stop')")
    p.click("#execute")
    p.wait_for_function(
        "document.querySelector('#runStatus').textContent.includes('重試')"
    )
    p.click("#stopRun")
    p.wait_for_timeout(1500)
    assert p.evaluate("probe.compiles") == 1
    p.evaluate("reset('unavailable'); Studio.open('m07')")
    assert p.is_hidden("#usePlay")
    p.click("#warm")
    p.wait_for_selector("#usePlay", timeout=10000)
    assert p.evaluate(
        "new Set(probe.builds).size===2 && !probe.jobs.length && !probe.compiles"
    )
    p.click("#usePlay")
    p.wait_for_selector("#execute:enabled")
    assert p.inner_text("#stdout") == "native fallback"
    assert p.evaluate("probe.compiles===1 && !probe.jobs.length")
    assert not p.is_checked("#preferNative")
    p.evaluate("reset('timeout'); Studio.open('l04net')")
    p.click("#warm")
    probe = run()
    assert len(set(probe["builds"])) == 2
    assert [m for m, _ in probe["jobs"]] == ["POST", "GET", "GET"]
    assert len({path for _, path in probe["jobs"]}) == 1
    assert p.inner_text("#stdout") == "resumed"
    print(
        "PASS: timeout, diagnostics, throttle, cancellation, failover, same-job recovery"
    )


if __name__ == "__main__":
    with (
        http.server.ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(Quiet, directory=ROOT)
        ) as server,
        sync_playwright() as pw,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        try:
            page = browser.new_page()
            page.route("https://**/*", lambda route: route.abort())
            check(page, f"http://127.0.0.1:{server.server_port}/")
        finally:
            browser.close()
            server.shutdown()
