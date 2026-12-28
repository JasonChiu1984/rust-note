'use strict'
// Deadlines include body decoding. Parent cancellation always wins over a retry.
const RunIO = (() => {
  function transient(message, delay = 0) {
    return Object.assign(Error(message), { retryable: true, delay })
  }
  function http(response) {
    const n = response.status,
      msg = 'HTTP ' + n
    const h = response.headers.get('Retry-After')
    const wait = !h ? 0 : /^\d+$/.test(h) ? Number(h) * 1000 : Date.parse(h) - Date.now()
    // A CORS-hidden Retry-After is indistinguishable from a missing value.
    // Don't guess when the service will lift a rate limit.
    if (n === 429 && (!h || !Number.isFinite(wait))) return Error(msg)
    if ([408, 429, 500, 502, 503, 504].includes(n))
      return transient(msg, Math.max(0, wait || 0, n === 429 ? 3000 : 0))
    return Object.assign(Error(msg), { status: n })
  }
  function pause(signal, ms) {
    return new Promise((resolve, reject) => {
      signal.throwIfAborted()
      const stop = () => {
        clearTimeout(id)
        reject(signal.reason)
      }
      const id = setTimeout(() => {
        signal.removeEventListener('abort', stop)
        resolve()
      }, ms)
      signal.addEventListener('abort', stop, { once: true })
    })
  }
  async function deadline(signal, ms, action) {
    signal.throwIfAborted()
    const ctrl = new AbortController()
    const cancel = () => ctrl.abort(signal.reason)
    signal.addEventListener('abort', cancel, { once: true })
    let id
    const reset = (wait = ms) => {
      clearTimeout(id)
      id = setTimeout(() => ctrl.abort(transient('連線逾時')), wait)
    }
    reset()
    try {
      const result = await action(ctrl.signal, reset)
      ctrl.signal.throwIfAborted()
      return result
    } catch (e) {
      ctrl.signal.throwIfAborted()
      if (
        e instanceof TypeError &&
        /fetch|network|load failed|connection|aborted|body stream/i.test(e.message)
      )
        throw transient('網路中斷')
      throw e
    } finally {
      clearTimeout(id)
      signal.removeEventListener('abort', cancel)
    }
  }
  async function retry(signal, report, label, action, limit = 1) {
    for (let i = 0; ; i++) {
      signal.throwIfAborted()
      try {
        return await action(i)
      } catch (e) {
        signal.throwIfAborted()
        if (i > 0 && e.retryable) e.retries = i
        if (!e.retryable || i >= limit || e.delay > 12000 || !navigator.onLine) throw e
        const delay = Math.max(e.delay || 0, 1000 * 2 ** i + Math.random() * 250)
        report(
          e.message +
            ' · ' +
            (delay / 1000).toFixed(1) +
            ' 秒後' +
            label +
            '（' +
            (i + 1) +
            '/' +
            limit +
            '）',
        )
        await pause(signal, delay)
      }
    }
  }
  const connected = new Set()
  function preconnect(url) {
    if (connected.has(url)) return
    const link = document.createElement('link')
    link.rel = 'preconnect'
    link.crossOrigin = 'anonymous'
    link.href = url
    document.head.append(link)
    connected.add(url)
  }
  return { deadline, retry, http, transient, pause, preconnect }
})()
