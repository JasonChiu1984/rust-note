// A fresh opaque-origin frame owns each worker. Python (including "import js")
// cannot access the classroom window, its origin's cookies or saved notes.
function runPython(job, signal, ready) {
  const cdn = 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'
  async function worker(event) {
    try {
      const { base, path, input, arg, source, files, driver } = event.data
      importScripts(base + 'pyodide.js')
      const py = await loadPyodide({ indexURL: base })
      if (/\bsqlite3\b/.test(source)) await py.loadPackage('sqlite3')
      const fs = py.FS
      fs.mkdirTree('/work/src')
      fs.mkdirTree('/work/book')
      fs.chdir('/work/book')
      for (const [name, body] of Object.entries(files)) fs.writeFile(name, body)
      fs.writeFile(path, source)
      py.globals.set('_job', JSON.stringify({ path, input, arg, source }))
      postMessage({ ready: true })
      const result = await py.runPythonAsync(driver)
      postMessage(JSON.parse(result))
    } catch (e) {
      postMessage({ error: String(e) })
    }
  }
  function frame() {
    const send = (data) => parent.postMessage(data, '*')
    addEventListener(
      'message',
      (e) => {
        if (e.source !== parent) return
        try {
          const u = URL.createObjectURL(new Blob([e.data.script], { type: 'text/javascript' }))
          const w = new Worker(u)
          w.onmessage = (m) => send(m.data)
          w.onerror = (err) => send({ error: err.message || 'Worker 載入失敗' })
          w.postMessage(e.data.job)
        } catch (err) {
          send({ error: String(err) })
        }
      },
      { once: true },
    )
  }
  const driver = [
    'import sys, io, traceback, types, ast, inspect, json, linecache',
    '_p = json.loads(_job)',
    '_file, _src = _p["path"], _p["source"]',
    'class _Stream(io.StringIO):',
    '    def write(self, s):',
    '        if self.tell() + len(s) > 64000: raise OverflowError("輸出超過 64000 字元")',
    '        return super().write(s)',
    '_out, _err = _Stream(), _Stream()',
    'sys.stdout, sys.stderr, sys.stdin = _out, _err, io.StringIO(_p["input"])',
    'sys.argv = [_file] + ([] if _p.get("arg") is None else [_p["arg"]])',
    '_mod = sys.modules["__main__"] = types.ModuleType("__main__")',
    '_mod.__file__ = _file',
    'linecache.cache[_file] = (len(_src), None, _src.splitlines(True), _file)',
    '_ok = True',
    'try:',
    '    _tree = ast.parse(_src, _file)',
    '    for _stmt in _tree.body:',
    '        if isinstance(_stmt, ast.Expr) and isinstance(_stmt.value, ast.Call) and ast.unparse(_stmt.value.func) == "asyncio.run" and len(_stmt.value.args)==1 and not _stmt.value.keywords:',
    '            _stmt.value = ast.copy_location(ast.Await(_stmt.value.args[0]), _stmt.value)',
    '    _code = compile(_tree, _file, "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)',
    '    _task = eval(_code, vars(_mod))',
    '    if inspect.isawaitable(_task): await _task',
    'except SystemExit as _exit:',
    '    _ok = _exit.code in (None, 0)',
    '    if not _ok and not _err.tell(): print("SystemExit:", _exit.code, file=_err)',
    'except BaseException as _exc:',
    '    _ok = False',
    '    traceback.print_exception(type(_exc), _exc, _exc.__traceback__.tb_next, file=_err)',
    'json.dumps(dict(ok=_ok,out=_out.getvalue(),err=_err.getvalue()))',
  ].join('\n')
  const entry = studioCatalog.items[job.key]
  return new Promise((resolve, reject) => {
    const f = document.createElement('iframe')
    f.hidden = true
    f.setAttribute('sandbox', 'allow-scripts')
    f.title = 'Python 隔離執行區'
    f.srcdoc =
      "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src 'unsafe-inline' 'unsafe-eval' blob: " +
      cdn +
      '; connect-src ' +
      cdn +
      '; worker-src blob:"><script>(' +
      frame +
      ')()<\/script>'
    function finish(result) {
      window.removeEventListener('message', receive)
      signal.removeEventListener('abort', cancel)
      f.remove()
      if (result.error) reject(Error(String(result.error)))
      else resolve(result)
    }
    function cancel() {
      finish({ error: '已停止' })
    }
    function receive(e) {
      if (e.source !== f.contentWindow || e.origin !== 'null' || !e.data) return
      if (e.data.ready) {
        ready()
        return
      }
      finish(e.data)
    }
    window.addEventListener('message', receive)
    signal.addEventListener('abort', cancel, { once: true })
    f.onload = () =>
      f.contentWindow.postMessage(
        {
          script: 'onmessage=' + worker.toString(),
          job: {
            driver,
            base: cdn,
            path: entry.path.split('/').pop(),
            input: job.stdin || '',
            arg: job.arg,
            source: job.code,
            files: {
              'zone.txt': studioCatalog.zone,
              ...(/^s4[45]py$/.test(job.key) ? studioCatalog.files : {}),
              '../src/schema.sql': studioCatalog.items.c18.code,
              '../src/v2.sql': studioCatalog.items.c42.code,
              '../src/audit.sql': studioCatalog.items.c43.code,
            },
          },
        },
        '*',
      )
    document.body.append(f)
  })
}
