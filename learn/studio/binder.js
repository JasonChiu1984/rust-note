'use strict'
// A launch token belongs to one disposable Binder server. Never put it in a
// query string, a draft, an error message, or a shared site configuration.
const HarborOnline = (() => {
  const revision = '4c092dc7eb2d2d18fb46af3aa92fe11f82cc7523'
  const build = '/build/gh/JasonChiu1984/rust-note/'
  const phases = {
    waiting: '等待 Binder 分配資源',
    fetching: '正在取得教材',
    building: '正在建置編譯環境，首次可能需要數分鐘',
    pushing: '正在保存編譯環境',
    built: '編譯環境已就緒',
    launching: '正在啟動個人教室',
  }
  const options = { credentials: 'omit', cache: 'no-store', referrerPolicy: 'no-referrer' }
  const hubs = ['gesis.mybinder.org', '2i2c.mybinder.org']
  let session,
    nextHub = 0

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
    return { base: server.href.replace(/\/?$/, '/'), token, last: Date.now() }
  }

  async function launch(signal, report, reset, hub) {
    report('正在連接 Binder · ' + hub)
    const response = await fetch('https://' + hub + build + revision, {
      ...options,
      signal,
      headers: { Accept: 'text/event-stream' },
    })
    if (!response.ok) throw RunIO.http(response)
    if (!response.body) throw RunIO.transient('瀏覽器無法接收 Binder 啟動進度。')
    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = '',
      previous = ''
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
          if (typeof event?.phase !== 'string') continue
          const phase = event.phase.toLowerCase()
          if (phase === 'ready') return sessionInfo(event)
          if (phase === 'failed') throw RunIO.transient('Binder 額滿或建置失敗')
          if (Object.hasOwn(phases, phase) && phase !== previous) {
            // Heartbeats and repeated wait messages cannot extend the deadline.
            previous = phase
            const prebuiltLaunch = phase === 'launching' && hub === hubs[0]
            reset(prebuiltLaunch ? 45000 : phase === 'building' || phase === 'pushing' ? 300000 : 90000)
            report(phases[phase])
          }
        }
        if (done) throw RunIO.transient('Binder 啟動連線中斷')
      }
    } finally {
      reader.cancel().catch(() => {})
    }
  }

  // The reader may explicitly launch one room while studying the lesson.
  // An editor that opens before launch completes takes over that same request.
  let lessonStart
  function mount(container, onSelect) {
    connect()
    const row = document.createElement('div')
    row.className = 'primer'
    row.innerHTML =
      '<button type="button" class="btn alt" data-prime>先啟動 Binder</button><span role="status"></span>'
    const button = row.querySelector('button')
    const status = row.querySelector('span')
    // The reader copies the code immediately following each source bar.
    if (container.matches('.reader .bar')) container.before(row)
    else container.after(row)
    let refresh
    function draw() {
      clearTimeout(refresh)
      if (!row.isConnected) return
      const waiting = lessonStart && !lessonStart.ctrl.signal.aborted
      const fresh = freshFor()
      button.disabled = !!fresh
      button.textContent = waiting ? '取消啟動' : fresh ? 'Binder 已就緒' : '先啟動 Binder'
      status.textContent = waiting
        ? lessonStart.phase
        : fresh
          ? '這個分頁可沿用教室。'
          : '讀題時預先準備教室，按執行才送出程式。'
      if (fresh) refresh = setTimeout(draw, fresh + 10)
      else if (waiting) refresh = setTimeout(draw, 500)
    }
    row.refresh = draw
    draw()
    button.onclick = async () => {
      if (lessonStart) {
        lessonStart.ctrl.abort()
        return
      }
      onSelect()
      const ctrl = new AbortController()
      const launch = { ctrl, phase: '正在連接教室' }
      lessonStart = launch
      const timer = setTimeout(() => ctrl.abort(Error('啟動逾時')), 720000)
      launch.pending = start(ctrl.signal, (msg) => {
        launch.phase = msg
        launch.report?.(msg)
      })
      draw()
      let message
      try {
        await launch.pending
      } catch (e) {
        message = ctrl.signal.aborted ? '已停止等待教室。' : '啟動失敗。' + e.message
      } finally {
        clearTimeout(timer)
        if (lessonStart === launch) lessonStart = null
        draw()
        if (message) status.textContent = message
      }
    }
  }
  async function prepare(signal, report) {
    signal.throwIfAborted()
    const launch = lessonStart
    if (!launch || launch.ctrl.signal.aborted) return start(signal, report)
    const cancel = () => launch.ctrl.abort(signal.reason)
    signal.addEventListener('abort', cancel, { once: true })
    launch.report = report
    report(launch.phase)
    try {
      return await launch.pending
    } finally {
      signal.removeEventListener('abort', cancel)
    }
  }

  async function start(signal, report) {
    if (session && Date.now() - session.last >= 60000) {
      report('正在確認教室連線')
      try {
        const { base, token } = session
        await RunIO.deadline(signal, 8000, async (s) => {
          const r = await fetch(base + 'api/status', {
            ...options,
            signal: s,
            redirect: 'error',
            headers: { Authorization: 'token ' + token },
          })
          if (!r.ok || !(await r.json()).started) throw Error('教室已回收')
        })
        session.last = Date.now()
      } catch {
        signal.throwIfAborted()
        session = undefined
        report('教室未回應，正在重新連線')
      }
    }
    if (!session) {
      session = await RunIO.retry(signal, report, '切換 Binder 節點', async () => {
        const hub = hubs[nextHub]
        nextHub = 1 - nextHub
        // Even apparently valid but cycling phases have a hard per-hub budget.
        return RunIO.deadline(signal, 345000, (attempt) =>
          RunIO.deadline(attempt, 90000, (s, reset) => launch(s, report, reset, hub)),
        )
      })
    }
    signal.throwIfAborted()
    document.querySelector('.primer')?.refresh?.()
    return session
  }
  async function execute(request, signal, report, stopped) {
    let pending = false,
      send,
      current
    try {
      for (let i = 0; i < 2; i++) {
        current = await prepare(signal, report)
        const { base, token } = current
        const id = Array.from(crypto.getRandomValues(new Uint8Array(16)), (n) =>
          n.toString(16).padStart(2, '0'),
        ).join('')
        send = (method, cancel) =>
          fetch(base + 'api/harbor/' + id + (method !== 'DELETE' ? '?wait=1' : ''), {
            ...options,
            method,
            signal: cancel,
            redirect: 'error',
            body: method === 'POST' ? JSON.stringify(request) : undefined,
            headers: { Authorization: 'token ' + token, 'Content-Type': 'application/json' },
          })
        report('教室已就緒 · 正在送出程式', 2)
        pending = true
        try {
          const response = await RunIO.deadline(signal, 12000, async (s) => {
            const res = await send('POST', s)
            if (res.ok) {
              report(request.key.endsWith('net') ? '正在讀取模擬站資料' : '正在執行 Harbor 專案', 2)
              return { ok: true, body: await res.json().catch(() => null) }
            }
            return res
          })
          if (response.ok) {
            if (typeof response.body?.ok === 'boolean') {
              pending = false
              current.last = Date.now()
              return response.body
            }
            break
          }
          if ([401, 403, 404, 410].includes(response.status)) {
            pending = false
            session = undefined
            if (!i) {
              report('教室已回收，正在重新啟動', 1)
              continue
            }
            throw Error(
              '重新啟動後仍無法使用教室（HTTP ' + response.status + '）。程式未送達執行器，請稍後再試。',
            )
          }
          if ([400, 409, 413, 429].includes(response.status)) pending = false
          if (response.status === 409) throw Error('上一個工作還在結束中，請稍候再按執行。')
          throw RunIO.http(response)
        } catch (e) {
          signal.throwIfAborted()
          if (!pending || !e.retryable) throw e
          // A lost acknowledgement is not permission to enqueue again.
          report('送出後未收到確認，正在查詢原工作', 2)
          await RunIO.pause(signal, Math.min(12000, e.delay || 500))
          break
        }
      }
      const running = request.key.endsWith('net') ? '正在啟動模擬站並讀取資料' : '正在執行 Harbor 專案'
      for (;;) {
        const result = await RunIO.retry(
          signal,
          report,
          '重試讀取原工作',
          (i) => {
            report(i ? '重新取得執行結果' : running, 2)
            return RunIO.deadline(signal, 13000, async (s) => {
              const res = await send('GET', s)
              if (!res.ok) throw RunIO.http(res)
              const data = await res.json().catch(() => null)
              if (typeof data?.ok !== 'boolean' && data?.running !== true) throw RunIO.transient('回覆不完整')
              return data
            })
          },
          2,
        )
        current.last = Date.now()
        if (typeof result.ok === 'boolean') {
          pending = false
          return result
        }
        await RunIO.pause(signal, 150)
      }
    } catch (e) {
      if (session === current && !signal.aborted && e.status !== 413 && !e.message.includes('上一個工作'))
        session = undefined
      if (pending) {
        let confirmed = false
        try {
          const r = await send('DELETE', AbortSignal.timeout(8000))
          confirmed = r.ok && (await r.json()).running === false
        } catch {
          /* Connection may have been lost. */
        }
        if (signal.aborted) stopped?.(confirmed)
        else throw Object.assign(Error(e.message), { confirmed, delay: e.delay, retries: e.retries })
      }
      throw e
    }
  }
  const freshFor = () => (session ? Math.max(0, 60000 - (Date.now() - session.last)) : 0)
  function connect() {
    if (!session && !navigator.connection?.saveData) RunIO.preconnect('https://' + hubs[nextHub])
  }
  return {
    mount,
    priming: () => !!lessonStart && !lessonStart.ctrl.signal.aborted,
    execute,
    prepare,
    freshFor,
    connect,
    connected: () => freshFor() > 0,
  }
})()
