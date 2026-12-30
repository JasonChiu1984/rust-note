"""Offline Chromium fault tests for Rust streaming and the reader's cold start button."""

import http.server
import shutil
import threading
from functools import partial
from pathlib import Path

from playwright.sync_api import sync_playwright


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def check(p, site):
    p.goto(site)
    p.evaluate("""()=>{
    window.http=0
    window.rooms=0
    window.sent=[]
    window.exports=[]
    window.WebSocket=class Fake{
      static OPEN=1
      constructor(){
        window.ws=this
        this.readyState=1
        setTimeout(()=>this.onopen?.(),0)
      }
      send(s){
        const packet=JSON.parse(s)
        sent.push(packet.type)
        if(packet.type==='websocket/connected')this.onmessage({data:s})
        if(packet.type.endsWith('Request'))this.meta=packet.meta
      }
      emit(type,payload,meta=this.meta){
        this.onmessage({data:JSON.stringify({type:'output/execute/wsExecute'+type,payload,meta})})
      }
      close(){ this.readyState=3 }
    }
    window.fetch=async(url,opts)=>{
      if(url.includes('play.rust-lang.org/execute')){
        http++
        return Response.json({success:true,stdout:'HTTP',stderr:''})
      }
      if(url.includes('/build/')){
        rooms++
        return new Promise(resolve=>{window.ready=()=>resolve(new Response('data: '+JSON.stringify(
        {phase:'ready',url:'https://gesis.mybinder.org/user/demo/',token:'example'}
        )+'\\n\\n'))})
      }
      if(url.includes('/api/harbor/')){
        exports.push(opts.method)
        return Response.json({ok:true,out:'native'})
      }
      throw Error('unexpected request')
    }
    Studio.open('m07')
    }""")
    p.click("#execute")
    p.wait_for_function("!!ws.meta")
    p.evaluate("""()=>{
        ws.emit('Begin')
        ws.emit('Stdout','stale',{sequenceNumber:-1})
        ws.emit('Stdout','<b>live</b>')
    }""")
    assert p.text_content("#terminal") == "<b>live</b>" and p.is_disabled("#execute")
    p.evaluate("ws.emit('End',{success:true})")
    p.wait_for_selector("#execute:enabled")
    assert p.inner_text("#stdout") == "<b>live</b>"
    p.click("#execute")
    p.evaluate("ws.onclose()")
    p.wait_for_selector("#execute:enabled")
    assert p.evaluate("http===0") and "未自動重送" in p.inner_text("#runStatus")
    p.click("#execute")
    p.wait_for_selector("#execute:enabled")
    assert p.evaluate("http===1") and p.inner_text("#stdout") == "HTTP"
    p.click(".dialogBar button")
    p.evaluate("location.hash='c42/read'")
    p.click("[data-prime]")
    p.click("[data-studio=c42]")
    p.click("#execute")
    assert p.evaluate("rooms===1 && !exports.length")
    p.evaluate("ready()")
    p.wait_for_selector("#execute:enabled")
    assert (
        p.evaluate('rooms===1 && exports.join()==="POST"')
        and p.inner_text("#stdout") == "native"
    )
    print(
        "PASS stale frames, preview, disconnect, explicit retry, single Binder launch and submission"
    )


if __name__ == "__main__":
    with (
        http.server.ThreadingHTTPServer(
            ("127.0.0.1", 0),
            partial(Quiet, directory=Path(__file__).resolve().parents[3]),
        ) as server,
        sync_playwright() as pw,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        page = browser.new_page()
        page.set_default_timeout(8000)
        page.route("https://**/*", lambda r: r.abort())
        try:
            check(page, f"http://127.0.0.1:{server.server_port}/")
        finally:
            browser.close()
            server.shutdown()
