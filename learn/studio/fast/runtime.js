'use strict'
// Only pristine, fingerprinted programs may use the prebuilt compiler output.
// No learner source goes to a WebAssembly worker, only arguments and input.
const LessonSpeed = (() => {
  const entries = typeof fastLessons === 'undefined' ? {} : fastLessons.entries
  const programs = new Map()
  let worker,
    expiry,
    active = false,
    catalog
  const root = 'learn/studio/fast/'
  function kind(key) {
    return entries[key]?.[0]
  }
  function wasm(key) {
    return !!kind(key) && !['native', 'python'].includes(kind(key))
  }
  async function digest(data) {
    if (typeof data === 'string') data = new TextEncoder().encode(data)
    return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', data)), (n) =>
      n.toString(16).padStart(2, '0'),
    ).join('')
  }
  async function matches(key, code) {
    if (!kind(key) || code !== studioCatalog.items[key].code || !globalThis.crypto?.subtle) return false
    catalog ??= digest('const studioCatalog=' + JSON.stringify(studioCatalog) + ';\n')
    return (await catalog) === fastLessons.catalog && (await digest(code)) === entries[key][1]
  }
  async function load(hash) {
    const res = await fetch(root + 'bin/' + hash + '.gz', {
      signal: AbortSignal.timeout(10000),
      cache: 'force-cache',
      credentials: 'omit',
    })
    if (!res.ok) throw Error('缺少預編譯檔')
    // Pages serves actual gzip files. Stream each body once, and never
    // instantiate the resulting code before checking its complete digest.
    if (
      res.body &&
      WebAssembly.compileStreaming &&
      !res.headers.has('content-encoding') &&
      /^application\/(x-)?gzip/.test(res.headers.get('content-type'))
    ) {
      const [code, check] = res.body.pipeThrough(new DecompressionStream('gzip')).tee()
      const [module, actual] = await Promise.all([
        WebAssembly.compileStreaming(new Response(code, { headers: { 'Content-Type': 'application/wasm' } })),
        new Response(check).arrayBuffer().then(digest),
      ])
      if (actual !== hash) throw Error('預編譯檔與教材版本不符')
      return module
    }
    let bytes = await res.arrayBuffer()
    if (new Uint8Array(bytes)[0] === 31) {
      const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
      bytes = await new Response(stream).arrayBuffer()
    }
    if ((await digest(bytes)) !== hash) throw Error('預編譯檔與教材版本不符')
    return WebAssembly.compile(bytes)
  }
  function program(key) {
    const hash = fastLessons.binaries[kind(key)]
    if (!programs.has(hash)) {
      if (programs.size >= 12) programs.delete(programs.keys().next().value)
      const promise = load(hash).catch((e) => {
        programs.delete(hash)
        throw e
      })
      programs.set(hash, promise)
    }
    return programs.get(hash)
  }
  function release() {
    clearTimeout(expiry)
    worker?.terminate()
    worker = null
  }
  function ensure() {
    if (!worker) {
      worker = new Worker(root + 'worker.js')
      worker.onerror = () => release()
    }
    clearTimeout(expiry)
    if (!active) expiry = setTimeout(release, 60000)
    return worker
  }
  function warm(key) {
    if (!wasm(key) || navigator.connection?.saveData || !globalThis.crypto?.subtle) return
    try {
      ensure()
      program(key).catch(() => {})
      matches(key, studioCatalog.items[key].code).catch(() => {})
    } catch {
      release()
    }
  }
  async function run(job, signal, report) {
    signal.throwIfAborted()
    const { key, stdin, arg } = job
    if (!(await matches(key, job.code))) throw Error('請重新編譯')
    report('正在載入預編譯程式', 1)
    const module = await program(key)
    signal.throwIfAborted()
    report('在瀏覽器執行 WebAssembly', 2)
    const target = ensure()
    active = true
    clearTimeout(expiry)
    return new Promise((resolve, reject) => {
      const abort = () => end(null)
      const timer = setTimeout(abort, 10000)
      function end(result) {
        clearTimeout(timer)
        active = false
        signal.removeEventListener('abort', abort)
        target.onmessage = null
        if (!result || typeof result.ok !== 'boolean') {
          release()
          reject(Error('無法啟動預編譯程式'))
        } else {
          target.onerror = () => release()
          expiry = setTimeout(release, 60000)
          resolve(result)
        }
      }
      signal.addEventListener('abort', abort, { once: true })
      target.onerror = abort
      target.onmessage = (e) => end(e.data)
      try {
        target.postMessage({
          module,
          key,
          kind: kind(key),
          stdin,
          arg,
          files: { 'zone.txt': studioCatalog.zone, ...studioCatalog.files },
        })
      } catch {
        abort()
      }
    })
  }
  return { warm, wasm, kind, matches, run }
})()
