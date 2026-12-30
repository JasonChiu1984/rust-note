'use strict'
// Optional, versionless Playground transport. Scope the remote filesystem to
// one editor. An unavailable handshake may fall back; a sent job never does.
const RustStream = (() => {
  const prefix = 'output/execute/wsExecute'
  let current,
    sequence = 0,
    retryAfter = 0
  function release() {
    current?.close()
  }
  function connect(key) {
    if (current?.key === key) return current
    release()
    if (!globalThis.WebSocket || Date.now() < retryAfter || !navigator.onLine) return null
    let ws
    try {
      ws = new WebSocket('wss://play.rust-lang.org/websocket')
    } catch {
      return null
    }
    let accept,
      active,
      expiry,
      closed = false,
      connected = false
    const ready = new Promise((resolve) => {
      accept = resolve
    })
    const session = { key, ready, close, run }
    current = session
    function send(type, id, payload) {
      ws.send(JSON.stringify({ type, meta: { sequenceNumber: id }, payload }))
    }
    function close(reason) {
      if (closed) return
      closed = true
      if (current === session) current = null
      clearTimeout(expiry)
      if (reason && reason.name !== 'AbortError') retryAfter = Date.now() + 30000
      accept(false)
      if (active) active.finish(null, reason || Error('已關閉串流。'))
      ws.onopen = ws.onclose = ws.onerror = ws.onmessage = null
      ws.close()
    }
    function lost() {
      close(Error('串流連線中斷。無法確認執行結果，未自動重送。'))
    }
    function idle() {
      clearTimeout(expiry)
      expiry = setTimeout(() => close(), 45000)
    }
    const hello = ++sequence
    expiry = setTimeout(lost, 2200)
    ws.onopen = () => {
      try {
        send('websocket/connected', hello, { iAcceptThisIsAnUnsupportedApi: true })
      } catch {
        lost()
      }
    }
    ws.onclose = ws.onerror = lost
    ws.onmessage = (e) => {
      let packet
      try {
        packet = JSON.parse(e.data)
      } catch {
        return lost()
      }
      if (!packet?.meta) return lost()
      const { type, meta, payload } = packet
      if (type === 'websocket/error') return lost()
      if (
        !connected &&
        type === 'websocket/connected' &&
        meta.sequenceNumber === hello &&
        payload?.iAcceptThisIsAnUnsupportedApi === true
      ) {
        connected = true
        idle()
        accept(true)
      } else if (active && meta.sequenceNumber === active.id) {
        active.message(type, payload)
      }
    }
    function run(payload, signal, report, preview) {
      signal.throwIfAborted()
      if (closed || ws.readyState !== WebSocket.OPEN || active) return null
      clearTimeout(expiry)
      const id = ++sequence
      return new Promise((resolve, reject) => {
        let out = '',
          err = '',
          began = false
        function abort() {
          try {
            send(prefix + 'Kill', id)
          } catch {}
          close(signal.reason)
        }
        const timer = setTimeout(() => close(Error('串流執行超過 25 秒。已中斷等待，未重送程式。')), 25000)
        function finish(value, error) {
          active = null
          signal.removeEventListener('abort', abort)
          clearTimeout(timer)
          if (!closed) idle()
          if (error) reject(error)
          else resolve(value)
        }
        function message(type, data) {
          if (type === prefix + 'Begin') {
            began = true
            report('Rust Playground 正在編譯', 2)
            // The lesson adapter supplies input through Cursor, as in HTTP mode.
            try {
              send(prefix + 'StdinClose', id)
            } catch {
              lost()
            }
          } else if (type === prefix + 'Stdout' || type === prefix + 'Stderr') {
            if (typeof data !== 'string') return lost()
            if (out.length + err.length + data.length > 192000)
              return close(Error('程式輸出過長，已停止接收。'))
            if (type === prefix + 'Stdout') out += data
            else err += data
            preview(out, err)
          } else if (type === prefix + 'End') {
            if (!began || typeof data?.success !== 'boolean') return lost()
            finish({ ok: data.success, out, err })
          }
        }
        active = { id, message, finish }
        signal.addEventListener('abort', abort, { once: true })
        try {
          send(prefix + 'Request', id, payload)
        } catch {
          lost()
        }
      })
    }
    return session
  }
  function warm(key) {
    if (!navigator.connection?.saveData) connect(key)
  }
  async function execute(key, payload, signal, report, preview) {
    signal.throwIfAborted()
    const s = connect(key)
    if (!s || !(await s.ready)) return null
    signal.throwIfAborted()
    return s.run(payload, signal, report, preview)
  }
  addEventListener('pagehide', release)
  return { warm, execute, release }
})()
