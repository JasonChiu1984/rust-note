// Edited buffers always use a disposable opaque-origin frame. Python (including "import js")
// cannot access the classroom window, its origin's cookies or saved notes.
const BrowserPython = (() => {
  const cdns = ['cdn', 'fastly'].map((host) => 'https://' + host + '.jsdelivr.net/pyodide/v0.27.7/full/')
  let clean,
    idle,
    spare,
    expiry,
    cache,
    preferred = 0
  // Cache only immutable runtime bytes, never an interpreter, input or answer.
  async function assets(base, signal) {
    if (cache?.base === base) return cache.files
    const names = [
      'pyodide.js',
      'pyodide.asm.js',
      'pyodide.asm.wasm',
      'python_stdlib.zip',
      'pyodide-lock.json',
    ]
    const files = Object.fromEntries(
      await Promise.all(
        names.map(async (name) => {
          const response = await fetch(base + name, {
            credentials: 'omit',
            referrerPolicy: 'no-referrer',
            signal,
          })
          if (!response.ok) throw RunIO.http(response)
          return [base + name, await response.blob()]
        }),
      ),
    )
    signal.throwIfAborted()
    cache = { base, files }
    return files
  }
  async function worker(event) {
    try {
      const { base, assets } = event.data
      const network = self.fetch.bind(self)
      self.fetch = (url, opts) =>
        assets[String(url)] ? Promise.resolve(new Response(assets[String(url)])) : network(url, opts)
      for (const name of ['pyodide.js', 'pyodide.asm.js']) {
        const url = URL.createObjectURL(assets[base + name])
        try {
          importScripts(url)
        } finally {
          URL.revokeObjectURL(url)
        }
      }
      const py = await loadPyodide({ indexURL: base })
      self.fetch = network
      const home = py.runPython(
        'import sys; (sys.stdin,sys.stdout,sys.stderr,sys.argv,sys.modules.get("__main__"))',
      )
      onmessage = async ({ data: { path, input, arg, source, files, driver, pristine } }) => {
        try {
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
          if (pristine) {
            py.globals.set('_home', home)
            py.runPython(
              'sys.stdin,sys.stdout,sys.stderr,sys.argv,sys.modules["__main__"]=_home\nlinecache.clearcache()\ndel _mod,_src,_code,_tree,_p,_job,_task,_out,_err',
            )
            fs.unlink(path)
          }
          postMessage(JSON.parse(result))
        } catch (e) {
          postMessage({ error: String(e) })
        }
      }
      postMessage({ loaded: true })
    } catch {
      postMessage({ error: 'Python 環境載入失敗' })
    }
  }
  function frame() {
    let w
    const send = (data) => parent.postMessage(data, '*')
    addEventListener('message', (e) => {
      if (e.source !== parent) return
      try {
        if (w) {
          w.postMessage(e.data.job)
          return
        }
        const u = URL.createObjectURL(new Blob([e.data.script], { type: 'text/javascript' }))
        w = new Worker(u)
        w.onmessage = (m) => send(m.data)
        w.onerror = (err) => send({ error: err.message || 'Worker 載入失敗' })
        w.postMessage(e.data.job)
      } catch (err) {
        send({ error: String(err) })
      }
    })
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
  function create(base) {
    const f = document.createElement('iframe')
    f.hidden = true
    f.setAttribute('sandbox', 'allow-scripts')
    f.title = 'Python 隔離執行區'
    f.srcdoc =
      "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src 'unsafe-inline' 'unsafe-eval' blob: " +
      base +
      '; connect-src ' +
      base +
      '; worker-src blob:"><script>(' +
      frame +
      ')()<\/script>'
    let loaded = false,
      started = false,
      send,
      finish,
      notify,
      failure
    let timer = setTimeout(() => failed('載入 Python 逾時'), 19000)
    const loading = new AbortController()
    function dispose() {
      loading.abort()
      clearTimeout(timer)
      window.removeEventListener('message', receive)
      f.remove()
    }
    function failed(reason) {
      if (!started && cache?.base === base) cache = null
      failure = started ? Error(reason) : RunIO.transient(reason)
      dispose()
      finish?.({ failure })
    }
    function receive(e) {
      if (e.source !== f.contentWindow || e.origin !== 'null' || !e.data) return
      if (e.data.error) return failed(started ? String(e.data.error) : '無法載入 Python 或套件')
      if (e.data.loaded && !loaded) {
        loaded = true
        preferred = cdns.indexOf(base)
        clearTimeout(timer)
        send?.()
      } else if (e.data.ready && !started) {
        started = true
        clearTimeout(timer)
        notify()
      } else if (started && typeof e.data.ok === 'boolean') finish(e.data)
    }
    window.addEventListener('message', receive)
    f.onload = async () => {
      try {
        const files = await assets(base, loading.signal)
        f.contentWindow?.postMessage(
          { script: 'onmessage=' + worker.toString(), job: { base, assets: files } },
          '*',
        )
      } catch {
        if (!loading.signal.aborted) failed('無法下載 Python')
      }
    }
    document.body.append(f)
    return {
      dispose,
      async run(job, signal, ready) {
        signal.throwIfAborted()
        if (failure) throw failure
        const abort = () => {
          release()
          finish({ failure: signal.reason })
        }
        try {
          const result = await new Promise((resolve) => {
            finish = resolve
            notify = ready
            signal.addEventListener('abort', abort, { once: true })
            send = () => {
              // Overlap the next clean interpreter with package I/O. The
              // spare receives no source or input until its own Run click.
              if (
                /\bsqlite3\b/.test(job.source) ||
                (job.pristine && (!navigator.deviceMemory || navigator.deviceMemory >= 4))
              )
                warm()
              timer = setTimeout(() => failed('載入 Python 套件逾時'), 12000)
              f.contentWindow.postMessage({ job }, '*')
            }
            if (loaded) send()
          })
          if (result.failure) throw result.failure
          if (job.pristine && !signal.aborted && result.ok) {
            started = false
            send = finish = notify = null
            clean = this
            idle = setTimeout(() => {
              if (clean === this) {
                clean = null
                dispose()
              }
            }, 60000)
          }
          return result
        } finally {
          signal.removeEventListener('abort', abort)
          if (clean !== this) dispose()
        }
      },
    }
  }
  function release() {
    clearTimeout(expiry)
    spare?.dispose()
    spare = null
  }
  function warm(key) {
    if (clean && LessonSpeed.kind(key) === 'python') return
    if (!spare && !navigator.connection?.saveData) {
      spare = create(cdns[preferred])
      expiry = setTimeout(release, 60000)
    }
  }
  async function run(job, signal, ready, report) {
    const entry = studioCatalog.items[job.key]
    // These 14 reviewed sources use only local, default lesson data.
    // Neither custom input nor edits may enter the reusable interpreter.
    const pristine =
      LessonSpeed.kind(job.key) === 'python' &&
      job.stdin === entry.input &&
      job.arg === undefined &&
      (await LessonSpeed.matches(job.key, job.code))
    signal.throwIfAborted()
    const payload = {
      pristine,
      driver,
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
    }
    const first = preferred
    return RunIO.retry(signal, report, '切換 Python 下載節點', (i) => {
      report(i ? '正在從備援節點載入 Python' : '正在準備 Python 隔離區', 1)
      let instance
      if (pristine && clean) {
        instance = clean
        clean = null
        clearTimeout(idle)
      } else {
        instance = spare || create(cdns[(first + i) % cdns.length])
        clearTimeout(expiry)
        spare = null
      }
      return instance.run(payload, signal, ready).catch((error) => {
        if (!signal.aborted) release()
        throw error
      })
    })
  }
  return { warm, release, run }
})()
