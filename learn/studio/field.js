const Field = (() => {
  const stock = 'https://www.twse.com.tw/exchangeReport/STOCK_DAY?response=json&stockNo=2330'
  const weather =
    'https://api.open-meteo.com/v1/forecast?latitude=25.04&longitude=121.56&hourly=temperature_2m,precipitation&timezone=Asia%2FTaipei&forecast_days=1'
  const labs = {
    l01: [
      '網路爬蟲',
      '從一頁文章索引擷取連結',
      '同一篇文章有首頁連結、段落錨點和追蹤參數。去重後，這一頁有幾篇站內文章？',
      ['教材索引頁', 'HTML 解析器', '站內路徑集合'],
      ['下載一頁', '解析 href', '篩選來源', '依路徑去重'],
      [
        '瀏覽器只抓本站的練習頁。「擷取兩頁」依固定清單逐頁下載，合併兩頁正文後才交給解析器。程式以 https://example.org/ 作為虛構基準網址，不會向頁面裡的連結送出請求。',
        'Rust 的 scraper 以 CSS 選擇器取得有 href 的 a 元素。Url::join 解析相對路徑，再以 origin 核對協定、主機與連接埠。Python 的 HTMLParser 由事件驅動，Go 用 encoding/xml 逐個取出 token，限這份標籤成對閉合的 XHTML 子集。',
        '範例只把 /articles/ 下的路徑當鍵，忽略查詢與片段。若網站以 ?id= 分文章，就得改用包含識別參數的鍵。去重只需保留已見路徑，輸出順序仍按首次出現。',
      ],
      '先按「還原範例」回到單頁樣本（兩頁模式已含 go），再在索引加入 /articles/rust#borrow 和 /articles/go。預期只多出 /articles/go。再移除一個閉合標籤，比較 HTML 和 XML 解析器的反應。',
      '正式採集前先確認授權、使用條款及 robots.txt。限制並行數、快取結果，收到 429 依 Retry-After 延後。跨來源遭拒時請使用授權 API。',
      '擷取教材索引',
      'learn/studio/labs/list.html',
    ],
    l02: [
      '股市資料',
      '台股收盤價與三日均線',
      '一筆 104 元的收盤價，前一筆是 102 元。漲幅和三日均線各需要多少筆資料？',
      ['TWSE 2330', '交易日與收盤價', '單日漲幅、MA3'],
      ['抓取當月', '檢查欄位', '核對順序', '取最後三筆'],
      [
        '「抓取本月資料」向臺灣證券交易所查詢 2330 各日成交資訊。讀取「日期」與「收盤價」欄名，民國年加 1911，移除千分位逗號。畫面上的日期以資料列為準。',
        '每列使用 YYYY-MM-DD 與正數價格，日期嚴格遞增才納入。空值、停牌標記與重複列都應先釐清，不能補成零。月初不足三筆時保留原輸入。',
        '日漲跌幅 = (本日收盤 ÷ 前一交易日收盤 − 1) × 100%。MA3 取最後三個交易日的算術平均。範例用浮點數顯示，實際結算要指定幣別、定點精度與捨入規則。',
      ],
      '用內建 100、102、104 驗算。應得到 1.96% 與 102.00。再把第二個價格改成 0，觀察分母檢查是否先攔下輸入。',
      '使用未還原收盤價，除息日的價格變化不等於投資總報酬。這是歷史成交資料練習，無即時報價或投資建議。',
      '抓取本月資料',
      stock,
    ],
    l03: [
      '天氣分析',
      '臺北逐時氣溫與降水量',
      '氣溫取最低與最高，降水量則按小時相加。同樣是數字，為什麼不能都取平均？',
      ['Open-Meteo', '逐時對齊', '溫度範圍與雨量'],
      ['查詢臺北', '核對單位', '檢查缺值', '彙整時段'],
      [
        '使用臺北座標 25.04、121.56，時區 Asia/Taipei。查詢一個當地日的逐時預報。資料來源為 Open-Meteo，並非測站實測。',
        '用相同索引把 time、temperature_2m 和 precipitation 對齊。逐時降水量是前一小時的累積深度，畫面範圍標示預報時間點。時間戳不連續或數值為 null 時拒絕匯入。',
        '逐列維護最低溫、最高溫與累積降水。對 n 筆輸入只需走一次。Rust 與 Go 的統計狀態固定大小，Python 範例保留氣溫串列，試著改成逐筆更新。',
      ],
      '把第二列雨量從 0.2 改成 0.0，總量會從 1.7 變成 1.5 mm。再輸入負雨量，確認資料被拒絕。',
      '欄位是 mm 而非降雨機率。預報可能修訂。保留資料時間、查詢位置和時區，才能和後續批次比較。',
      '抓取今日預報',
      weather,
    ],
    l04: [
      'Modbus TCP',
      '從保持暫存器讀取溫度',
      '回覆最後兩個位元組是 00 FD。設備表指定有號 16 位元整數，倍率 0.1 °C。讀值是多少？',
      ['本機讀取端', 'TCP · 功能碼 03', '模擬站 1'],
      ['讀足 7 bytes', '核對 MBAP', '判別 03 / 83', '大端序換算'],
      [
        '請求 00 07 00 00 00 06 01 03 00 00 00 01 讀取偏移 0、數量 1。站號是 01。設備表上的 40001 常對應 offset 0，實際仍以手冊為準。',
        '回覆先核對交易識別碼 7、協定 0 與站號 1。Length = 5 包含站號、功能碼、資料位元組數和兩個資料位元組，因此總長 6 + 5。TCP 可能分段，實際連線示範使用 readexactly。',
        '03 02 表示功能碼與兩個資料位元組。00 FD 解成 253，再除以 10。若是 83 02，功能碼最高位代表例外，02 是非法資料位址，不能當成溫度。',
      ],
      '把最後兩個位元組改為 FF 9C，預期 −10.0 °C。再用 00 07 00 00 00 03 01 83 02，觀察例外解說。切到「連線實作」，將 start = 0 改成 start = 1。「執行失敗」和例外碼 02 是這一步的預期結果，表示模擬站已回覆非法資料位址。',
      '三語練習解析單一封包。另開「連線實作」即可在臨時環境啟動 TCP 伺服器和讀取端。只示範讀取，不連線至工廠設備。',
    ],
    l05: [
      'OPC UA',
      '先看 ACK，再讀取節點',
      '連線成功可以證明溫度有效嗎？先讀懂傳輸層的回覆，再檢查資料值的品質與時間。',
      ['asyncua Client', '安全通道與工作階段', '模擬 OPC UA Server'],
      ['HEL / ACK', '開啟工作階段', '解析 NodeId', '讀取與驗證'],
      [
        '三語練習解析 UA TCP Acknowledge。41 43 4B 46 是 ACKF，1C 00 00 00 代表共 28 bytes。後面五個小端序 UInt32 依序是版本、接收緩衝區、傳送緩衝區、最大訊息和區塊數。',
        '這個練習要求版本 0 且緩衝區至少 8192 bytes。最後兩個 0 表示該欄未指定上限。ACK 只確認傳輸參數，尚未讀到節點。',
        '「連線實作」在臨時環境內啟動 asyncua 伺服器。客戶端用 urn:harbor:line1 查 namespace index，再定位字串識別字 Temp。檢查 StatusCode 與 Double 型別。以 UTC 計算 SourceTimestamp 的資料年齡，這座同機模擬站僅接受 0 到 30 秒。缺值、過期或來自未來都停止讀取。',
      ],
      '先把封包的 1C 改成 1B，應拒絕長度不符的回覆。再於連線實作中只把 client.get_node 那行的 Temp 改為 Missing，觀察 BadNodeIdUnknown。把 stamp = data.SourceTimestamp 暫改為 stamp = None，檢查時間缺漏會不會被攔下。再改成 stamp = datetime(2000, 1, 1, tzinfo=timezone.utc)，觀察過期資料的診斷。',
      '模擬站僅綁定 127.0.0.1，為了觀察流程使用 NoSecurity。產線應驗證雙方憑證，採用 SignAndEncrypt 和最小讀取權限，另檢查時間戳是否過期。',
    ],
  }
  function navigation(id) {
    return (
      '<nav class="fieldTabs" aria-label="實驗室主題">' +
      Object.entries({ lab: ['訂單實驗室'], ...labs })
        .map(
          ([k, [label]]) =>
            '<a href="#' +
            (k === 'lab' ? k : 'field/' + k) +
            '" ' +
            (id === k ? 'aria-current="page"' : '') +
            '>' +
            label +
            '</a>',
        )
        .join('') +
      '</nav>'
    )
  }
  function render(t) {
    if (!Object.hasOwn(labs, t)) t = 'l01'
    const [label, title, lead, arch, flow, notes, task, caution, button, url] = labs[t]
    const row = (a, sep) =>
      a.map((s) => '<span>' + esc(s) + '</span>').join('<b aria-hidden="true">' + sep + '</b>')
    $('.wrap').innerHTML =
      navigation(t) +
      '<article class="field"><div class="over">實作 ' +
      t.slice(1) +
      '　/　' +
      label +
      '</div><h1>' +
      title +
      '</h1><p class="lead">' +
      lead +
      '</p>' +
      '<section class="bench"><h2>動手試試</h2><p>先用內建樣本，也可以在編輯器修改標準輸入。' +
      (url ? '輸入框上方可重新抓取資料。' : '') +
      '</p><div class="actions">' +
      ['rs', 'py', 'go', ...(!url ? ['net'] : [])]
        .map(
          (lang, i) =>
            '<button class="btn ' +
            (i ? 'alt' : '') +
            '" data-field="' +
            t +
            lang +
            '">' +
            I('play', 15) +
            ['Rust', 'Python', 'Go', '連線實作'][i] +
            '</button>',
        )
        .join('') +
      '</div></section>' +
      (t === 'l01'
        ? '<details><summary>查看瀏覽器的兩頁抓取程式</summary><pre>' +
          esc(crawl.toString()) +
          '</pre><p>逐個等待 fetch，遇到非成功狀態就停止。只取教學站的兩份固定文件，不跟隨外部轉址。合併後預期依序讀到 stock、rust、go 三條路徑。</p></details>'
        : '') +
      '<h2>架構圖</h2><div class="sequence">' +
      row(arch, '↔') +
      '</div><h2>流程圖</h2><div class="sequence flow">' +
      row(flow, '→') +
      '</div><h2>實作拆解</h2><ol>' +
      notes.map((s) => '<li>' + s + '</li>').join('') +
      '</ol><h2>改一個條件</h2><p>' +
      task +
      '</p><p class="tip">' +
      caution +
      '</p>' +
      (url ? '<a target="_blank" rel="noopener noreferrer" href="' + esc(url) + '">查看來源資料 ↗</a>' : '') +
      (t === 'l03'
        ? '　<a href="https://open-meteo.com/" target="_blank" rel="noopener noreferrer">Weather data by Open-Meteo</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>，本頁重整欄位並計算區間。'
        : '') +
      '</article>'
    for (const button of $$('[data-field]')) {
      button.onclick = () => Studio.open(button.dataset.field)
      if(button.dataset.field.endsWith('net')) HarborOnline.mount(button.parentElement,()=>{})
      if(LessonSpeed.wasm(button.dataset.field))
        button.addEventListener('pointerenter',()=>LessonSpeed.warm(button.dataset.field),{once:true})
    }
  }
  async function crawl() {
    const pages = []
    for (const path of ['list.html', 'next.html']) {
      const res = await fetch('learn/studio/labs/' + path, {
        redirect: 'error',
        credentials: 'omit',
        signal: AbortSignal.timeout(15000),
      })
      if (!res.ok) throw Error('HTTP ' + res.status)
      const doc = new DOMParser().parseFromString(await res.text(), 'text/html')
      if (!doc.querySelector('a[href]')) throw Error('索引空白')
      pages.push(doc.body.innerHTML)
    }
    return '<html><body>' + pages.join('\n') + '</body></html>'
  }
  function normalize(k, data) {
    if (k === 'l01') {
      if (!data.includes('/articles/')) throw Error('索引頁格式不符')
      return data
    }
    const rows = []
    if (k === 'l02') {
      const i = data.fields?.indexOf('日期'),
        j = data.fields?.indexOf('收盤價')
      if (data.stat !== 'OK' || !(i >= 0 && j >= 0) || !Array.isArray(data.data) || data.data.length < 3)
        throw Error('本月有效交易日不足三日或欄位異動')
      for (const r of data.data) {
        const m = /^(\d{2,3})\/(\d\d)\/(\d\d)$/.exec(r[i])
        const raw = String(r[j]).trim()
        if (!m || !/^\d{1,3}(,\d{3})*(\.\d+)?$|^\d+(\.\d+)?$/.test(raw)) throw Error('日期或收盤價缺漏')
        const d = [Number(m[1]) + 1911, m[2], m[3]].join('-'),
          x = Number(raw.replaceAll(',', ''))
        if (
          !Number.isFinite(x) ||
          x <= 0 ||
          new Date(d).toISOString().slice(0, 10) !== d ||
          (rows.length && rows.at(-1).split(' ')[0] >= d)
        )
          throw Error('日期順序或價格有誤')
        rows.push(d + ' ' + x.toFixed(2))
      }
    } else {
      const { time, temperature_2m: t, precipitation: r } = data.hourly || {}
      if (
        data.timezone !== 'Asia/Taipei' ||
        data.hourly_units?.temperature_2m !== '°C' ||
        data.hourly_units?.precipitation !== 'mm' ||
        time?.length !== 24 ||
        t?.length !== 24 ||
        r?.length !== 24
      )
        throw Error('時區、單位或筆數不符')
      for (let i = 0; i < 24; i++) {
        const ts = (x) => Date.parse(time[x] + '+08:00')
        const day = time[0].slice(0, 10)
        if (day !== new Date(Date.now() + 8 * 3600000).toISOString().slice(0, 10))
          throw Error('預報日期與臺北今日不同，請檢查裝置時間與來源日期')
        if (
          time[i] !== day + 'T' + String(i).padStart(2, '0') + ':00' ||
          new Date(day).toISOString().slice(0, 10) !== day
        )
          throw Error('需要同一天 00 到 23 時的整點預報')
        if (
          !Number.isFinite(ts(i)) ||
          (i && ts(i) - ts(i - 1) !== 3600000) ||
          !Number.isFinite(t[i]) ||
          !Number.isFinite(r[i]) ||
          r[i] < 0
        )
          throw Error('預報值缺漏或時間不連續')
        rows.push([time[i], t[i], r[i]].join(' '))
      }
    }
    return rows.join('\n') + '\n'
  }
  function connect(key, active) {
    const k = key.slice(0, 3)
    const [label, , , , , , , , text, url] = labs[k]
    if (!url) return
    const input = $('#stdinput')
    input.insertAdjacentHTML(
      'beforebegin',
      '<button id="refreshData">' + text + '</button><p id="sourceInfo" role="status"></p>',
    )
    const btn = $('#refreshData'),
      msg = $('#sourceInfo')
    const describe = () =>
      (msg.textContent =
        input.value === studioCatalog.items[key].input
          ? '內建教學樣本'
          : '自訂或先前載入的輸入，未自動更新。')
    describe()
    input.addEventListener('input', describe)
    let more
    if (k === 'l01') {
      btn.insertAdjacentHTML('afterend', '<button id="twoPages">擷取兩頁</button>')
      more = $('#twoPages')
      more.onclick = () => process(true)
    }
    btn.onclick = () => process(false)
    async function process(multi) {
      const prev = input.value
      if (more) more.disabled = true
      btn.disabled = true
      msg.textContent = '擷取中…'
      try {
        const res = multi
          ? null
          : await fetch(url, {
              credentials: 'omit',
              referrerPolicy: 'no-referrer',
              signal: AbortSignal.timeout(18000),
            })
        if (!multi && !res.ok) throw Error('HTTP ' + res.status)
        const value = multi ? await crawl() : normalize(k, k === 'l01' ? await res.text() : await res.json())
        if (!active()) return
        if (input.value !== prev) throw Error('擷取期間輸入已改動')
        if (
          prev !== studioCatalog.items[key].input &&
          value !== prev &&
          !confirm('以新資料取代目前標準輸入？')
        ) {
          describe()
          return
        }
        input.value = value
        input.dispatchEvent(new Event('input'))
        msg.textContent =
          label +
          ' · ' +
          ['', '教材索引', 'TWSE 2330', 'Open-Meteo'][+k.slice(1)] +
          ' · 擷取於 ' +
          new Date().toLocaleString('zh-TW') +
          '。請執行以分析下方資料。'
      } catch (e) {
        if (active()) msg.textContent = '未更新，保留原輸入。' + e.message
      } finally {
        btn.disabled = false
        if (more) more.disabled = false
      }
    }
  }
  return { navigation, render, connect, normalize }
})()
