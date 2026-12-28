'use strict'
// A launch token belongs to one disposable Binder server. Never put it in a
// query string, a draft, an error message, or a shared site configuration.
const HarborOnline = (() => {
  const revision = '612c5a1fbbcca8eddac19f9b939ca41ed170d697'
  const build = 'https://mybinder.org/build/gh/JasonChiu1984/rust-note/' + revision
  const phases = {
    waiting: '等待 Binder 分配資源',
    fetching: '正在取得教材',
    building: '正在建置編譯環境，首次可能需要數分鐘',
    pushing: '正在保存編譯環境',
    built: '編譯環境已就緒',
    launching: '正在啟動個人教室',
  }
  const options = { credentials: 'omit', cache: 'no-store', referrerPolicy: 'no-referrer' }
  let session

  function sessionInfo({ url, token }) {
    const server = new URL(url)
    if (
      server.protocol !== 'https:' ||
      server.port ||
      server.username ||
      server.password ||
      server.search ||
      server.hash ||
      !server.pathname.includes('/user/') ||
      !(/\.mybinder\.org$/.test(server.hostname) || server.hostname === 'notebooks.gesis.org') ||
      !token ||
      typeof token !== 'string'
    )
      throw Error('Binder 回傳的教室位置無法驗證，請稍後重試。')
    return { base: server.href.replace(/\/?$/, '/'), token }
  }

  async function launch(signal, report) {
    report('正在連接 Binder')
    const response = await fetch(build, { ...options, signal, headers: { Accept: 'text/event-stream' } })
    if (!response.ok) throw Error('Binder HTTP ' + response.status + '，請稍後重試。')
    if (!response.body) throw Error('瀏覽器無法接收 Binder 啟動進度。')
    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''
    try {
      for (;;) {
        const { value, done } = await reader.read()
        buffer += decoder.decode(value, { stream: !done })
        const lines = buffer.split(/\r?\n/)
        buffer = done ? '' : lines.pop()
        for (const line of lines) {
          if (!line.startsWith('data:')) continue
          let event
          try {
            event = JSON.parse(line.slice(5))
          } catch {
            continue
          }
          const phase = String(event.phase).toLowerCase()
          if (phase === 'ready') return sessionInfo(event)
          if (phase === 'failed') throw Error('Binder 未能建立教室，可能額滿或建置失敗。請稍後再執行。')
          if (Object.hasOwn(phases, phase)) report(phases[phase])
        }
        if (done) throw Error('Binder 啟動連線中斷，請重新執行。')
      }
    } finally {
      reader.cancel().catch(() => {})
    }
  }

  function pause(signal) {
    return new Promise((resolve, reject) => {
      signal.throwIfAborted()
      const stop = () => {
        clearTimeout(id)
        reject(signal.reason)
      }
      const id = setTimeout(() => {
        signal.removeEventListener('abort', stop)
        resolve()
      }, 1000)
      signal.addEventListener('abort', stop, { once: true })
    })
  }

  async function execute(request, signal, inform, stopped) {
    let started = Date.now(),
      label
    const tick = () => inform(label + ' · ' + Math.floor((Date.now() - started) / 1000) + ' 秒')
    function report(text) {
      if (text === label || signal.aborted) return
      label = text
      tick()
    }
    const timer = setInterval(tick, 1000)
    let send,
      pending = false
    try {
      if (!session) session = await launch(signal, report)
      signal.throwIfAborted()
      const { base, token } = session
      const id = Array.from(crypto.getRandomValues(new Uint8Array(16)), (n) =>
        n.toString(16).padStart(2, '0'),
      ).join('')
      send = (method, body, cancel = signal) =>
        fetch(base + 'api/harbor/' + id, {
          ...options,
          method,
          signal: cancel,
          redirect: 'error',
          body,
          headers: { Authorization: 'token ' + token, 'Content-Type': 'application/json' },
        })
      report('正在送出目前的程式')
      pending = true
      let res = await send('POST', JSON.stringify(request))
      for (;;) {
        if (res.status === 409) throw Error('上一個工作還在結束中，請稍候再按執行。')
        if (!res.ok) throw Error('Binder HTTP ' + res.status + '，請重新執行。')
        const result = await res.json().catch(() => null)
        if (typeof result?.ok === 'boolean') {
          pending = false
          return result
        }
        if (result?.running !== true) throw Error('教室已離線，請重新執行。')
        report(request.key.endsWith('net') ? '正在啟動模擬站並讀取資料' : '正在執行 Harbor 專案')
        await pause(signal)
        res = await send('GET')
      }
    } catch (e) {
      if (!signal.aborted && !e.message.includes('上一個工作')) session = undefined
      if (pending) {
        let confirmed = false
        try {
          const response = await send('DELETE', undefined, AbortSignal.timeout(8000))
          confirmed = response.ok && (await response.json()).running === false
        } catch {
          /* The server may already be gone. */
        }
        if (signal.aborted) stopped?.(confirmed)
      }
      if (e instanceof TypeError)
        throw Error('無法連接 Binder，教室可能已回收或網路中斷。請重新執行以建立連線。')
      throw e
    } finally {
      clearInterval(timer)
    }
  }
  return { execute }
})()
