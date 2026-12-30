'use strict'
const Studio = (() => {
  const { items } = studioCatalog
  const privateHost = document.documentElement.dataset.private === 'true'
  const names = { py: 'Python', rs: 'Rust', go: 'Go', sql: 'SQL', toml: 'TOML', sh: 'Shell' }
  const cache = new Map()
  let preferNative = false,
    goBinder = true
  const storage = 'harbor-draft-'
  let password = '',
    editor,
    job,
    closing
  function load(k) {
    if (cache.has(k)) return cache.get(k)
    try {
      return JSON.parse(sessionStorage.getItem(storage + k)) || {}
    } catch {
      return {}
    }
  }
  function stash(k, value) {
    cache.set(k, value)
    try {
      if (Object.keys(value).length) sessionStorage.setItem(storage + k, JSON.stringify(value))
      else sessionStorage.removeItem(storage + k)
      return true
    } catch {
      return false
    }
  }
  // rusqlite reports a byte offset in the failing statement, which may be
  // a suffix of a batch. Never jump to the Rust test harness line for SQL.
  function sqlLocation(log, source) {
    const m = /SqlInputError \{[^\n]*?sql: ("(?:[^"\\]|\\.)*"), offset: (\d+)/.exec(log)
    if (!m) return 0
    try {
      const statement = JSON.parse(m[1])
      const start = source.indexOf(statement)
      if (!statement || start < 0 || source.lastIndexOf(statement) !== start) return 0
      const bytes = new TextEncoder().encode(statement)
      const offset = Number(m[2])
      if (offset > bytes.length) return 0
      const prefix = new TextDecoder('utf-8', { fatal: true }).decode(bytes.subarray(0, offset))
      return source.slice(0, start + prefix.length).split('\n').length
    } catch {
      // A truncated or ambiguous log can still show the compiler message.
      return 0
    }
  }
  function explain(log, kind, offset = 0) {
    if (kind === 'sql' && /SqlInputError|syntax error/i.test(log)) {
      const missing = log.match(/msg: "no such (column|table|function): ([^"\\\n]{1,96})"/i)
      if (missing) {
        const what = {
          column: '找不到欄位「' + missing[2] + '」。請對照資料表定義，並檢查 FROM 或 JOIN 的別名。',
          table: '找不到資料表「' + missing[2] + '」。請確認表名與建立或遷移的執行順序。',
          function: '找不到函式「' + missing[2] + '」。請檢查函式名稱及目前的 SQLite 版本是否支援。',
        }
        return 'SQLite ' + what[missing[1].toLowerCase()]
      }
      const near = log.match(/near \\?"([^"\\\n]{1,64})\\?": syntax error/i)
      const where = near
        ? '請檢查「' + near[1] + '」與前一個詞的拼法、逗號和括號。'
        : '請核對關鍵字、括號和敘述結尾。'
      return 'SQLite 無法解析這段 SQL。' + where + 'offset 是從本次 SQL 片段開頭算起的 UTF-8 位元組數。'
    }
    if (kind === 'rs' && log.includes('E0308')) {
      const pair = log.match(/expected `([^`\n]+)`, found `([^`\n]+)`/)
      if (pair) {
        const [, want, got] = pair
        const tip =
          got === '&str' && /^[iu](8|16|32|64|128|size)$/.test(want)
            ? '整數常值可直接寫數字。const 初始化不能直接用 parse。若在執行時取得文字，請用 parse::<' +
              want +
              '>() 轉換並處理失敗。'
            : got === '()'
              ? '檢查區塊最後一行是否多了分號，或缺少回傳值。'
              : '對照宣告與右側運算式，檢查是否需要借用或轉換型別。'
        return '型別不符。這裡需要 ' + want + '，實際得到 ' + got + '。' + tip
      }
    }
    if (kind === 'go') {
      const missing = log.match(/\.go:\d+:\d+: undefined: ([^\s]+)/)
      if (missing)
        return (
          '名稱尚未定義。請核對 ' +
          missing[1] +
          ' 的大小寫與宣告位置。若來自其他套件，請檢查 import 與套件前綴。'
        )
    }
    if (kind === 'py') {
      const key = log.match(/^KeyError:\s*(.+)$/m)
      if (key)
        return (
          '找不到鍵 ' +
          key[1].slice(0, 90) +
          '。請用 key in mapping 確認鍵是否存在，或用 mapping.get(key, 預設值)。值為 0 的鍵也可以存在。'
        )
      const missing = log.match(/^NameError: name '([^']+)' is not defined/m)
      if (missing)
        return (
          '名稱尚未定義。執行到這一行時找不到 ' +
          missing[1] +
          '。請檢查拼字，並確認賦值或 import 已在可見的作用域內執行。'
        )
    }
    if (kind === 'sh' && /syntax error.*then/i.test(log))
      return 'Shell 語法錯誤。檢查 if 和 then 之間是否有條件，條件後要換行或加分號，最後用 fi 結束。也請核對引號是否成對。'
    if (/CHECK constraint failed|ConstraintViolation|SqliteFailure.*constraint/i.test(log)) {
      const check = log.match(/CHECK constraint failed: ([^"\n]+)/i)
      return (
        'SQLite 拒絕這一筆資料。' +
        (check ? '檢查 CHECK 條件 ' + check[1].slice(0, 80) + '。' : '請比對資料表的約束。') +
        '對照失敗測試寫入的數值，確認邊界是否包含等號。'
      )
    }
    if (kind === 'rs' && log.includes('E0599'))
      return '這個型別沒有可用的同名方法。先看編譯器指出的接收者型別，核對方法拼字與提供方法的 trait 是否已匯入。'
    const assertion =
      log.match(/left:\s*([^\n]+)\n\s*right:\s*([^\n]+)/) ||
      log.match(/got (.+?), want ([^\n]+)/) ||
      log.match(/AssertionError: ([^\n]+?) != ([^\n]+)/)
    if (assertion && /assertion|--- FAIL|AssertionError/i.test(log))
      return (
        '斷言失敗。這個比較的兩邊是 ' +
        assertion[1].slice(0, 100) +
        ' 與 ' +
        assertion[2].slice(0, 100) +
        '。請先確認測試的期望值，再檢查實際運算。'
      )
    if (kind === 'go') {
      log = log.match(/^.*?\.go:\d+:\d+:.*$/m)?.[0] || log
      if (/cannot use|mismatched types/.test(log))
        return 'Go 型別不符。檢查切片元素或參數的宣告型別。字串和整數不能互換，若要產生十進位文字，使用 strconv.Itoa(n)。'
      if (/declared and not used|declared but not used/.test(log))
        return 'Go 不允許宣告後未使用的區域變數。請使用或移除該變數，並核對拼字。若是在 range 迴圈中不需要索引，可用 _ 略過。'
    }
    if (kind === 'rs' && log.includes('E0382')) {
      const moved = log.match(/moved value: .([\w.]+)./)
      const at = log.match(/^\s*(\d+) \|[^\n]*\n\s*\|[^\n]*\bmoved here/m)
      if (moved && at)
        return (
          moved[1] +
          ' 在第 ' +
          (Number(at[1]) - offset) +
          ' 行已移動。再次使用前，先想想接收端能否改為借用。需要獨立副本時，可在移動前呼叫 clone()。'
        )
    }
    if (kind === 'py' && /^(?:[\w.]+\.)?ZeroDivisionError\b/.test(log))
      return '分母是零。請先判斷分母，再進行除法。'
    const rules = [
      [
        /教室暫存空間不足|No space left on device|Disk quota exceeded/i,
        '教室的儲存空間已用完。請先下載草稿，再重新整理網頁建立新教室。',
      ],
      [
        /invalid table header/i,
        'TOML 表頭格式不符。請檢查表頭的左右中括號，若缺少結尾請補上 ]，例如 [toolchain]。',
      ],
      [/unclosed table/i, 'TOML 表頭缺少右中括號。請在名稱後補上 ]，例如 [dependencies]。'],
      [/duplicate key/i, '同一個 TOML 表格內不能重複定義名稱。請搜尋這個鍵，合併或刪除重複設定。'],
      [
        /signal: killed|signal: 9|Signals.SIGKILL/i,
        '執行環境提前終止了子程序。請先還原範例再試，若原始範例仍無法執行，可能是雲端資源或服務限制。',
      ],
      [
        /TOML parse error|invalid table header|invalid .*manifest|failed to parse manifest/i,
        '檢查 TOML 標題的中括號、字串引號和重複的鍵。套件宣告須與 Cargo.lock 一致。',
      ],
      [
        /lock file .* needs to be updated|--locked.*prevent|no matching package named|offline mode/i,
        '教室依 Cargo.lock 離線編譯。請保留原套件與版本，改動相依套件時需另建個人環境。',
      ],
      [
        /toolchain .*not installed|could not download file|could not download nonexistent rust version/i,
        '此教室已安裝 Rust 1.90.0、rustfmt 和 Clippy。請核對 channel 與 components。',
      ],
      [/address already in use|AddressInUse/i, '連接埠已被占用。確認上一個服務已結束，再重新執行。'],
      [/輸出超過 96 KB/, '請減少迴圈中的列印次數，改為只顯示前幾筆及總數。'],
      [
        /missing source time|stale or future source time/,
        '檢查來源時間戳與 UTC 時鐘。模擬站只接受最近 30 秒的資料，品質 Good 仍可能是過期值。',
      ],
      [/expected Double/, '核對節點的 VariantType。此例只接受 Double，文字或整數都不能直接當成溫度。'],
      [/ACK length|ACK fields/, '核對 ACKF、28 位元組總長和小端序。緩衝區長度欄從第 13 與 17 個位元組開始。'],
      [
        /need 3 closes|date or price/,
        '均線需要三個依序排列的交易日。檢查日期是否存在、使用 YYYY-MM-DD、沒有重複且價格為正。',
      ],
      [
        /weather row/,
        '時間請用 HH:00 或 YYYY-MM-DDTHH:00，逐列相隔一小時。檢查溫度與非負降水量。拒絕缺值，避免用零替代缺測。',
      ],
      [
        /E0382|borrow of moved value/,
        '值已移動。先找出取得所有權的呼叫。只讀資料時把參數改為借用，需要兩份獨立資料時才考慮 clone()。',
      ],
      [/E0499|E0502/, '可變借用與其他借用重疊。找出第一次借用的最後一次使用，縮小它的作用域，再修改容器。'],
      [
        /E0597|E0716|does not live long enough/,
        '被借用的值先離開了作用域。先以 let 綁定擁有者，再建立參照，確保擁有者活得夠久。',
      ],
      [
        /E0308|mismatched types|cannot use .* as/,
        '型別不符。比較 expected 與 found，檢查尾端分號是否讓回傳值變成 ()，以及函式要求的是值還是參照。',
      ],
      [
        /E0425|undefined:|NameError|UnboundLocalError/,
        '名稱尚未定義。檢查大小寫、宣告順序與作用域，注意區塊內建立的變數。',
      ],
      [/E0596|E0384/, '這個綁定不能修改。確認需要改動後，再為綁定加 mut，或傳入 &mut 參照。'],
      [/E0277/, '缺少所需的 trait 實作。從 required by 找出限制，檢查傳入型別、格式化符號或 ? 的錯誤轉換。'],
      [
        /E043[23]|ModuleNotFoundError|no required module|unresolved import/,
        '執行環境找不到套件或模組。先核對拼字與匯入路徑，專案內相依請在完整環境執行。',
      ],
      [/IndentationError|TabError/, '同一層使用一致的縮排。檢查冒號後的第一行，避免混用 Tab 和空格。'],
      [
        /SyntaxError|syntax error|expected one of|expected .+found|unclosed delimiter|unexpected closing/is,
        '解析器在這裡無法繼續。由標記行往上一行檢查引號、括號、逗號與區塊結尾。',
      ],
      [
        /ZeroDivisionError|divide by zero|divide .+ by zero/i,
        '分母是零。替空資料或零筆樣本定義處理方式，再進行除法。',
      ],
      [
        /IndexError|index out of|out of bounds/i,
        '索引超出範圍。長度為 n 時最後一格是 n − 1，空集合沒有第一格。',
      ],
      [
        /TypeError|invalid operation/,
        '運算元型別或函式參數不合。檢查錯誤指出的兩個型別，特別留意輸入字串和數字。',
      ],
      [
        /KeyError|JSONDecodeError|invalid character/,
        '資料欄位或格式不符。查看輸入的第一筆紀錄，分辨缺值、空陣列及錯誤頁面。',
      ],
      [
        /imported and not used|declared and not used/,
        'Go 會拒絕未使用的匯入或區域變數。刪除多餘宣告，或讓結果參與運算。',
      ],
      [
        /Modbus exception 02/,
        '已收到設備回覆。例外碼 02 表示非法資料位址，這是改成 start = 1 的預期結果。請改回偏移 0、數量 1。',
      ],
      [
        /MBAP|byte count|frame length/,
        '檢查封包長度與交易編號。Modbus 的 Length 包含 Unit ID，資料長度欄位則只計暫存器內容。',
      ],
      [
        /BadNodeIdUnknown|BadNodeIdInvalid/,
        '伺服器查無這個節點。讀取時才會查詢伺服器。請回到 client.get_node，核對由 URI 取得的 namespace index，以及識別字 Temp 的大小寫與型別。',
      ],
      [
        /assertion|AssertionError|--- FAIL|FAILED \(|test result: FAILED/i,
        '測試執行到了斷言。對照失敗案例中的實際值與期望值，追查第一次改變狀態的那一行。',
      ],
      [
        /deadlock|timed out|timeout|逾時/i,
        '執行沒有在期限內結束。檢查迴圈終止條件、通道兩端和鎖，編譯服務忙碌時也可能逾時。',
      ],
      [
        /ValueError|invalid digit|ParseInt|invalid syntax/,
        '檢查輸入能否轉成需要的型別，以及數值和參數是否落在本課允許的範圍。',
      ],
      [
        /panic|unwrap|expect\(/,
        '程式主動中止。沿 panic 顯示的來源位置回查哪個條件不成立，對可預期的錯誤提供分支。',
      ],
    ]
    return (
      rules.find(([pattern]) => pattern.test(log))?.[1] ||
      names[kind] +
        ' 執行沒有正常結束。先查看第一個錯誤和檔名，保留一處修改再重跑，區分編譯、輸入與執行階段的問題。'
    )
  }
  function locationLine(s, file, offset) {
    if (file.endsWith('.toml'))
      return Number(
        s.match(/(?:Cargo|rust-toolchain)\.toml:(\d+):\d+/i)?.[1] ||
          s.match(/(?:at |^|\s)line (\d+), column/i)?.[1] ||
          0,
      )
    const firstError = s.search(/^error(?:\[E\d+\])?: (?!test failed)/m)
    if (firstError !== -1) s = s.slice(firstError)
    const lines = [
      ...s.matchAll(/File "([^"]+)", line (\d+)|(?:-->\s*|at )?([\w./-]+\.(?:rs|go|sh)):\s*(\d+)/g),
    ]
    const name = file.split('/').pop()
    const hits = lines.filter(
      (m) =>
        (m[1] || m[3]).endsWith(name) ||
        (!privateHost && /(?:prog(?:_test)?\.go|main\.rs|lib\.rs)$/.test(m[3])),
    )
    const m = file.endsWith('.py') ? hits.at(-1) : hits[0]
    return m ? Number(m[2] || m[4]) - (offset || 0) : 0
  }
  function stop() {
    if (job) {
      job.abort()
      job = null
    }
  }
  function open(key) {
    const v = items[key]
    if (!v) return
    if (closing) closing()
    const m = $('#modal'),
      inside = () => m.querySelector('.inside')
    const local = privateHost && !v.field
    const cloud = v.cloud && !local
    const python = v.lang === 'py'
    const fast = !local && LessonSpeed.wasm(key)
    const dualGo = fast && v.lang === 'go'
    const native = !local && LessonSpeed.kind(key) === 'native'
    const reusable = !local && LessonSpeed.kind(key) === 'python'
    const engine = fast
      ? names[v.lang] + (dualGo ? ' · WebAssembly / Binder / Playground' : ' · WebAssembly / Playground')
      : native
        ? 'Rust · 完整性測試'
        : local
          ? '個人容器'
          : cloud
            ? '完整專案 · Binder'
            : python
              ? 'Python · Pyodide'
              : v.lang === 'go'
                ? 'Go Playground'
                : 'Rust Playground'
    const switching = m.open
    const d = load(key)
    const k = key.slice(0, 3)
    const siblings = ['py', 'go', 'rs', 'net'].map((s) => k + s).filter((s) => items[s])
    const status = () => $('#runStatus')
    const label = v.tests ? '執行測試' : '執行'
    const notice = dualGo
      ? '原版可在瀏覽器執行。改寫或關閉本機執行時，預設送到 mybinder.org 的個人教室，首次啟動需等待。可取消下方勾選改送 play.golang.org。本機載入失敗會改用 Go Playground。請勿輸入機密。'
      : fast
        ? '原始程式由瀏覽器執行，輸入和參數可修改。改動程式、關閉加速或載入失敗時，按執行會送至 ' +
          (v.lang === 'go' ? 'play.golang.org' : 'play.rust-lang.org') +
          '。請勿填入機密。'
        : native
          ? '預設送至 play.rust-lang.org。選用 Binder 可在預熱教室執行同一組檔案鎖與多執行緒測試。請勿填入私人資料。'
          : reusable
            ? '在瀏覽器執行。原版搭配預設輸入可沿用已載入的 Python 環境 60 秒。自行修改會使用獨立環境。'
            : cloud
              ? '免安裝。按「執行」會將程式與輸入送至公開服務 mybinder.org 的臨時環境。請勿填入機密或執行不可信的程式。首次啟動可能需數分鐘。可先啟動教室，準備期間能繼續編輯，不會送出程式。'
              : local
                ? '只在你的私人容器執行。請勿執行他人提供、未經確認的程式。'
                : python
                  ? '在瀏覽器的隔離區執行。首次下載 Python 需要幾秒鐘。'
                  : '按下執行會將目前的程式與輸入傳送至 ' +
                    (v.lang === 'go' ? 'play.golang.org' : 'play.rust-lang.org') +
                    '。請勿填入密碼或私人資料。'
    const special =
      !local &&
      !cloud &&
      (key === 'm03rs'
        ? '線上版將 extended_code 轉為 i32，以配合新版 rusqlite。'
        : ['c17', 'c18', 'c19', 'c20', 'c21', 'm02', 'm03', 'm04', 'm05', 'm06'].includes(key)
          ? '執行前六項業務測試。完整環境可跑全部十四項，包含並行競爭測試。'
          : ['c22', 'c42', 'c43', 'c44', 'm07', 'm11', 'm12'].includes(key)
            ? '使用 Harbor 核心與 9 項完整性測試。'
            : v.cases
              ? '以選取值作為第一個命令列參數。'
              : /^s4[45]/.test(key)
                ? '已附上 zone.txt、go.mod 和 other.txt。後者含 A區與一個換行。'
                : v.code.includes('asyncio.run(')
                  ? '頂層 asyncio.run 會交給瀏覽器既有的事件迴圈等待。'
                  : '')
    const destination = key.startsWith('l')
      ? '#field/' + k
      : key.startsWith('c')
        ? '#' + key + '/read'
        : '#' + k + '/' + (key.slice(3) || 'src')
    const html =
      '<div class="workbar"><div class="langs">' +
      (siblings.length > 1
        ? siblings
            .map(
              (s) =>
                '<button data-switch="' +
                s +
                '" aria-pressed="' +
                (key === s) +
                '">' +
                (s.endsWith('net') ? '連線實作' : names[items[s].lang]) +
                '</button>',
            )
            .join('')
        : '<b>' + names[v.lang] + '</b>') +
      '</div><span id="draft"></span><button id="restore">還原範例</button><button id="grab">複製</button><button id="store">下載</button></div>' +
      '<div class="workgrid"><section class="buffer"><div class="filehead">' +
      esc(v.path) +
      '<small class="panHint">↔ 左右滑動看長行</small></div><div id="buffer"></div></section>' +
      '<section class="runbox"><h3>' +
      engine +
      '</h3><p class="notice">' +
      esc(notice) +
      ' ' +
      esc(special || '') +
      '</p>' +
      (v.cases
        ? '<label for="param">命令列參數</label><select id="preset" aria-label="教材案例">' +
          v.cases
            .map(([arg, , desc], i) => '<option value="' + i + '">' + esc(arg + ' · ' + desc) + '</option>')
            .join('') +
          '<option value="-1">自行輸入</option></select><input id="param" maxlength="512"><p id="expected"></p>'
        : '') +
      (v.input !== undefined
        ? '<label for="stdinput">標準輸入</label><textarea rows="4" id="stdinput" maxlength="30000" spellcheck="false"></textarea>'
        : '') +
      (local
        ? '<label for="pair">個人環境配對碼</label><input id="pair" type="password" autocomplete="off" placeholder="見啟動時的終端機">'
        : '') +
      (cloud ? '<p class="engineNote">' + esc(v.cloud) + '</p>' : '') +
      (fast
        ? '<label class="boost"><input type="checkbox" id="preferWasm" checked> 原版在本機執行</label>'
        : native
          ? '<label class="boost"><input type="checkbox" id="preferNative"> 使用 Binder 執行 9 項測試</label>'
          : '') +
      (dualGo
        ? '<label class="boost"><input type="checkbox" id="goBinder"> Go 遠端編譯使用 Binder（取消則使用 Playground）</label>'
        : '') +
      '<div class="runrow"><button class="btn" id="execute" aria-keyshortcuts="Control+Enter Meta+Enter">' +
      I('play', 16) +
      label +
      '</button><button id="stopRun" class="btn alt" disabled>停止</button><small>Ctrl / ⌘ ↵</small></div>' +
      (cloud || native || dualGo ? '<button id="warm" class="btn alt">先啟動教室</button>' : '') +
      '<div class="runMeter" hidden><progress id="runProgress" max="3" value="1" aria-label="執行階段"></progress><small id="runTime"></small></div>' +
      '<div class="verdict" role="status" id="runStatus">尚未執行</div>' +
      (!local && !cloud
        ? '<div id="fallback" hidden><p>可改送程式與輸入至 mybinder.org，在臨時教室執行完整專案。首次啟動可能需要數分鐘，測試數和套件版本可能不同。請勿送出機密。</p><button class="btn alt" id="useBinder">改用 Binder 執行</button></div>'
        : '') +
      (native ? '<button class="btn alt" id="usePlay" hidden>改送至 Rust Playground 執行</button>' : '') +
      '<div id="terminal"></div>' +
      (local
        ? ''
        : '<details class="privateGuide"><summary>選用個人環境</summary><p>使用你自己的 GitHub Codespace 或本機 Docker。Codespaces 需登入，可能使用帳戶額度。保持連接埠私人。</p><a href="https://codespaces.new/JasonChiu1984/rust-note?quickstart=1" target="_blank" rel="noopener noreferrer">開啟 GitHub Codespaces ↗</a><ol><li>在儲存庫終端機執行 <code>sh learn/studio/start.sh</code>，首次建置需數分鐘。</li><li>開啟終端機印出的私人網址，接上 <code>' +
          esc(destination) +
          '</code>，點「' +
          (key.endsWith('net') ? '連線實作' : '編輯執行') +
          '」。</li><li>輸入終端機配對碼。要沿用此處的修改，請先複製再貼上。結束後停止 Codespace。</li></ol></details>') +
      '</section></div>'
    if (!m.open) modal('程式實作', html, 'wide studio')
    else inside().innerHTML = html
    let active = true,
      attempt = 0
    let initial = d.code ?? v.code
    let warming,
      tick,
      started,
      usingCloud,
      stage,
      sourceLabel = ''
    const stream = !local && !cloud && !python && v.lang !== 'go' && typeof RustStream !== 'undefined'
    const useWasm = $('#preferWasm'),
      useNative = $('#preferNative')
    const useGo = $('#goBinder')
    if (useGo) {
      useGo.checked = goBinder
      useGo.onchange = () => {
        goBinder = useGo.checked
      }
    }
    if (useNative) {
      useNative.checked = preferNative
      useNative.onchange = () => {
        preferNative = useNative.checked
      }
    }
    if (fast && initial === v.code) LessonSpeed.warm(key)
    if (stream && !useNative?.checked) {
      setTimeout(() => {
        if (active && !job && !useNative?.checked) RustStream.warm(key)
      }, 100)
    }
    const meter = $('.runMeter'),
      clock = $('#runTime'),
      bar = $('#runProgress')
    const warmButton = $('#warm')
    const fallback = $('#fallback')
    const usePlay = $('#usePlay')
    if (usePlay)
      usePlay.onclick = () => {
        if (job || warming) return
        preferNative = useNative.checked = false
        run()
      }
    const browserPython = python && !cloud && !local
    if (browserPython) BrowserPython.warm(key)
    if (!local && !cloud && !python)
      RunIO.preconnect(v.lang === 'go' ? 'https://play.golang.org' : 'https://play.rust-lang.org')
    let freshness
    function checkFreshness() {
      clearTimeout(freshness)
      if (!active || !warmButton || job || warming) return
      const remaining = HarborOnline.freshFor()
      warmButton.hidden = remaining > 0
      if (remaining) freshness = setTimeout(checkFreshness, remaining)
      else if (status()?.textContent.startsWith('教室已就緒'))
        inform('教室已閒置。可先確認連線，或直接執行。')
    }
    if (warmButton) {
      HarborOnline.connect()
      window.addEventListener('focus', checkFreshness)
      checkFreshness()
    }
    if (warmButton && HarborOnline.connected() && (cloud || useNative?.checked || useGo?.checked)) {
      warmButton.hidden = true
      inform('教室已就緒，可直接執行。')
    }
    function updateTime() {
      const spent = performance.now() - started
      clock.textContent =
        (usingCloud ? 'Binder · ' : sourceLabel + ' · ') +
        (bar.hidden ? '' : '階段 ' + stage + '/3 · ') +
        (spent < 1000 ? Math.ceil(spent) + ' ms' : (spent / 1000).toFixed(1) + ' 秒')
    }
    function meterStart() {
      delete clock.dataset.transport
      delete clock.dataset.firstOutputMs
      started = performance.now()
      stage = bar.value = 1
      meter.hidden = bar.hidden = false
      clearInterval(tick)
      updateTime()
      tick = setInterval(updateTime, 250)
    }
    function meterEnd() {
      clearInterval(tick)
      bar.hidden = true
      updateTime()
      if (clock.dataset.transport === 'WebSocket' && stage === 3 && clock.dataset.firstOutputMs)
        clock.textContent += ' · 首筆輸出 ' + clock.dataset.firstOutputMs + ' ms'
      $('#terminal').setAttribute('aria-busy', 'false')
    }
    function payload() {
      const a = { code: editor ? editor.read() : initial }
      if (v.cases) a.arg = $('#param').value
      if (v.input !== undefined) a.stdin = $('#stdinput').value
      return a
    }
    function inform(msg, cls = '') {
      if (status()) {
        if (status().textContent !== msg) status().textContent = msg
        status().className = 'verdict ' + cls
      }
    }
    function changed() {
      if (!active) return
      $('#grab').textContent = '複製'
      attempt++
      const data = payload()
      if (data.code === v.code) delete data.code
      if (data.stdin === v.input) delete data.stdin
      if (data.arg === v.cases?.[0][0]) delete data.arg
      const saved = stash(key, data)
      $('#draft').textContent = Object.keys(data).length
        ? saved
          ? '本分頁已暫存'
          : '僅存於記憶體'
        : '原始範例'
      if (job && warming) {
        stop()
        buttons(false)
        $('#terminal').setAttribute('aria-busy', 'false')
        warming.edited = true
        inform('已修改，請重新按執行。' + warming.phase)
      } else if (job) cancel()
      if (stream && !job && data.code && !useNative?.checked) RustStream.warm(key)
      if (browserPython && !job) BrowserPython.warm(Object.keys(data).length ? undefined : key)
      if ($('#terminal')?.childElementCount) inform('已修改，以下為上次結果。')
    }
    if (v.cases) {
      const input = $('#param'),
        sel = $('#preset')
      input.value = d.arg ?? v.cases[0][0]
      input.oninput = () => {
        const i = v.cases.findIndex((c) => c[0] === input.value)
        sel.value = String(i)
        $('#expected').textContent = i < 0 ? '自訂參數，沒有參考值。' : '教材參考值　' + v.cases[i][1]
        changed()
      }
      sel.onchange = () => {
        if (+sel.value < 0) {
          input.value = ''
          input.focus()
        } else input.value = v.cases[+sel.value][0]
        input.oninput()
      }
      input.oninput()
    }
    if ($('#stdinput')) {
      const input = $('#stdinput')
      input.value = d.stdin ?? v.input
      input.oninput = changed
    }
    if (local) {
      $('#pair').value = password
      $('#pair').oninput = (e) => (password = e.target.value.trim())
    }
    if (v.field) Field.connect(key, () => active)
    editor = makeBuffer($('#buffer'), v.lang, initial, changed)
    changed()
    $('#restore').onclick = () => {
      if (!confirm('還原程式碼和輸入？目前的草稿會被取代。')) return
      if (stream) RustStream.release()
      editor.replace(v.code)
      if (v.cases) {
        $('#param').value = v.cases[0][0]
        $('#param').oninput()
      }
      if ($('#stdinput')) {
        $('#stdinput').value = v.input
        $('#stdinput').dispatchEvent(new Event('input'))
      }
      if ($('#terminal')) $('#terminal').replaceChildren()
      changed()
      if (!warming) {
        meter.hidden = true
        inform('已還原，尚未執行。')
      }
    }
    $('#grab').onclick = async () => {
      const text = editor.read()
      $('#grab').textContent = '複製'
      try {
        await navigator.clipboard.writeText(text)
        if (active && text === editor.read()) $('#grab').textContent = '已複製'
      } catch {
        if (active) prompt('請手動複製', editor.read())
      }
    }
    $('#store').onclick = () => {
      const a = document.createElement('a')
      a.href = URL.createObjectURL(new Blob([editor.read()], { type: 'text/plain;charset=utf-8' }))
      a.download = v.path.split('/').pop()
      a.click()
      setTimeout(() => URL.revokeObjectURL(a.href), 2000)
    }
    function buttons(running) {
      $('#execute').disabled = running
      if (useWasm) useWasm.disabled = running
      if (useGo) useGo.disabled = running || !!warming
      if (useNative) useNative.disabled = running || !!warming
      $('#stopRun').disabled = !running && !warming
      if (warmButton) warmButton.hidden = running || !!warming || HarborOnline.connected()
      if (!running) checkFreshness()
      if (running || warming) {
        if (fallback) fallback.hidden = true
        if (usePlay) usePlay.hidden = true
      }
    }
    function abortWarm() {
      warming?.ctrl.abort()
      warming = null
    }
    if (warmButton)
      warmButton.onclick = async () => {
        if (job || warming) return
        const ctrl = new AbortController()
        usingCloud = true
        if (useGo) goBinder = useGo.checked = true
        if (useNative) preferNative = useNative.checked = true
        meterStart()
        const pending = HarborOnline.prepare(ctrl.signal, (msg) => {
          if (active && warming?.ctrl === ctrl) {
            warming.phase = msg
            inform(job ? msg + ' · 就緒後執行' : warming.edited ? '已修改，請重新按執行。' + msg : msg)
          }
        })
        warming = { ctrl, pending, phase: '正在啟動 Binder 教室' }
        buttons(false)
        inform('正在啟動 Binder 教室')
        const timer = setTimeout(() => ctrl.abort(Error('教室啟動逾時，請稍後再試。')), 720000)
        try {
          await pending
          if (active && !job && warming?.ctrl === ctrl) inform('教室已就緒，可直接執行。', 'ok')
        } catch (e) {
          if (active && !job && warming?.ctrl === ctrl) {
            inform('教室啟動失敗。' + e.message + '。尚未送出程式。', 'bad')
            if (usePlay) usePlay.hidden = false
          }
        } finally {
          clearTimeout(timer)
          if (active && warming?.ctrl === ctrl) {
            warming = null
            if (!job) {
              buttons(false)
              meterEnd()
            }
          }
        }
      }
    if (warmButton && HarborOnline.priming() && (cloud || useNative?.checked)) warmButton.click()
    function cancel(expired = false) {
      const onlyWarm = warming && !job
      abortWarm()
      stop()
      meterEnd()
      if (expired === true) {
        buttons(false)
        return
      }
      if (onlyWarm) {
        buttons(false)
        inform('已停止啟動教室，程式尚未送出。')
        return
      }
      buttons(false)
      inform(
        usingCloud
          ? stage === 1
            ? '已停止啟動教室，程式尚未送出。'
            : '已停止等待。正在通知 Binder 停止工作。'
          : sourceLabel === 'WebAssembly'
            ? '已停止本機執行。'
            : local || !python
              ? '已停止等待。遠端工作可能繼續至期限。'
              : '已停止執行。',
      )
    }
    function show(res) {
      const term = $('#terminal')
      const out = String(res.out || '').slice(0, 96000)
      const err = String(res.err || '').slice(0, 96000)
      if (typeof res.ok !== 'boolean') throw Error('執行器未回傳狀態')
      const log =
        v.lang === 'py' || !out
          ? err
          : /error\[|^error: (?!test failed)|panic:|prog\.go:\d+/m.test(err)
            ? err
            : err + '\n' + out
      // Read exception types from the traceback, never from user stdout.
      const diagnostic =
        v.lang === 'py'
          ? err.match(/^[\w.]+(?:Error|Exception|Exit|Interrupt)\b[^\n]*/gm)?.at(-1) || err
          : log
      let markup = ''
      if (!res.ok) {
        let n = v.lang === 'sql' ? sqlLocation(log, editor.read()) : locationLine(log, v.path, res.offset)
        if (key === 'l05net' && /BadNodeIdUnknown|BadNodeIdInvalid/.test(diagnostic)) {
          const declaration = editor
            .read()
            .split('\n')
            .findIndex((line) => /^\s*node\s*=\s*client\.get_node\(/.test(line))
          if (declaration >= 0) n = declaration + 1
        }
        const jump = n > 0 && n <= editor.read().split('\n').length
        markup =
          '<div class="diagnosis"><strong>如何排查</strong><p>' +
          esc(explain(diagnostic, v.lang, res.offset)) +
          '</p>' +
          (jump
            ? '<button class="btn alt" id="lineJump" data-row="' + n + '">查看第 ' + n + ' 行</button>'
            : '') +
          '</div>'
      }
      if (out) {
        const fold = !res.ok && v.lang === 'sql' && out.length > 2000
        markup += fold ? '<details><summary>展開完整測試輸出（含重複 SQL）</summary>' : '<b>標準輸出</b>'
        if (!out.trim())
          markup += '<p>只有空白字元，包含 ' + (out.match(/\n/g)?.length || 0) + ' 個換行。</p>'
        markup += '<pre id="stdout" tabindex="0"></pre>' + (fold ? '</details>' : '')
      }
      if (err)
        markup +=
          '<details ' +
          (!out || !res.ok || /warning:/.test(err) ? 'open' : '') +
          '><summary>診斷與標準錯誤</summary><pre id="stderr" tabindex="0"></pre></details>'
      term.innerHTML = markup || '<p>程式沒有產生輸出。</p>'
      // HTML parsing drops the first LF immediately following a <pre> tag.
      if (out) term.querySelector('#stdout').textContent = out
      if (err) term.querySelector('#stderr').textContent = err
      const target = v.cases?.find((c) => c[0] === $('#param').value)?.[1]
      const verdict = target == null ? '' : out === target + '\n' ? ' · 符合參考值' : ' · 與參考值不同'
      inform(res.ok ? '執行成功' + verdict : '執行失敗', res.ok ? 'ok' : 'bad')
      if ($('#lineJump')) $('#lineJump').onclick = () => editor.jump(Number($('#lineJump').dataset.row))
      if (innerWidth < 820) status().scrollIntoView({ block: 'nearest' })
    }
    async function run(backup = false) {
      if (job) return
      if (warming && useGo && useWasm?.checked && editor.read() === v.code) {
        abortWarm()
        meterEnd()
      }
      const useLocal = useWasm?.checked && editor.read() === v.code
      usingCloud = !!cloud || backup || !!useNative?.checked || (!useLocal && !!useGo?.checked)
      const service = v.lang === 'go' ? 'Go Playground' : 'Rust Playground'
      sourceLabel = local ? '私人容器' : python ? 'Pyodide' : useLocal ? 'WebAssembly' : service
      if (local && !password) {
        inform('請輸入終端機的配對碼。', 'bad')
        $('#pair').focus()
        return
      }
      const request = { key, ...payload() }
      if ((local || usingCloud) && new TextEncoder().encode(JSON.stringify(request)).length > 128000) {
        inform(
          '請縮短程式碼、參數或標準輸入。此環境每次最多接受 128,000 位元組，包含 UTF-8 程式、輸入與 JSON 欄位。',
          'bad',
        )
        return
      }
      const ctrl = new AbortController(),
        signal = ctrl.signal
      const serial = ++attempt
      job = ctrl
      buttons(true)
      if (!warming) meterStart()
      $('#terminal').setAttribute('aria-busy', 'true')
      function report(msg, step = stage) {
        if (job !== ctrl) return
        stage = bar.value = step
        updateTime()
        inform(msg)
      }
      $('#terminal').replaceChildren()
      function preview(out, err) {
        if (job !== ctrl) return
        const term = $('#terminal')
        let live = term.querySelector('pre')
        if (!live) {
          live = document.createElement('pre')
          live.tabIndex = 0
          term.append(live)
        }
        const output = out || err
        if (out && !clock.dataset.firstOutputMs)
          clock.dataset.firstOutputMs = String(Math.round(performance.now() - started))
        live.textContent = output.slice(-8000)
        inform(out ? '已收到程式輸出，等待結束狀態' : 'Rust Playground 編譯訊息')
      }
      const expire = () => {
        if (job !== ctrl) return
        cancel(true)
        inform(
          usingCloud
            ? 'Binder 等待逾時。請確認網路，稍後再次執行。'
            : browserPython && stage === 2
              ? 'Python 執行超過 12 秒，已停止。請檢查迴圈終止條件，縮小輸入後再執行。'
              : '等待逾時。請檢查網路、迴圈和通道，再重新執行。',
          'bad',
        )
      }
      let timeout = setTimeout(expire, usingCloud ? 900000 : local ? 190000 : 65000)
      if (warming) report(warming.phase + ' · 就緒後執行')
      else if (local) report('正在建立隔離容器…')
      try {
        let result
        if (local) {
          const res = await fetch('/run', {
            method: 'POST',
            body: JSON.stringify(request),
            headers: { 'Content-Type': 'application/json', 'X-Class-Key': password },
            signal,
          })
          if (!res.ok)
            throw Error(
              res.status === 403
                ? '請確認配對碼與私人網址。'
                : res.status === 429
                  ? '上一個容器尚未結束，請稍候。'
                  : 'HTTP ' + res.status,
            )
          result = await res.json()
          if (result.error) throw Error(result.error)
        } else if (usingCloud) {
          if (warming) await warming.pending
          signal.throwIfAborted()
          result = await HarborOnline.execute(request, signal, report, (confirmed) => {
            if (active && serial === attempt && status()?.textContent.startsWith('已停止等待')) {
              inform(confirmed ? 'Binder 已確認工作停止。' : '已停止等待，未收到 Binder 的停止確認。')
            }
          })
        } else if (python) {
          result = await BrowserPython.run(
            request,
            signal,
            () => {
              if (job !== ctrl) return
              report('Python 執行中…', 2)
              clearTimeout(timeout)
              timeout = setTimeout(expire, 12000)
            },
            report,
          )
        } else if (useLocal) {
          try {
            result = await LessonSpeed.run(request, signal, report)
          } catch {
            signal.throwIfAborted()
            sourceLabel = service + '（備援）'
            result = await Playground.remote(request, signal, report, preview)
          }
        } else result = await Playground.remote(request, signal, report, preview)
        if (job === ctrl) {
          clock.dataset.transport =
            result.transport ||
            (usingCloud
              ? 'Binder'
              : local
                ? 'Docker'
                : python
                  ? 'Pyodide'
                  : sourceLabel === 'WebAssembly'
                    ? 'WASI'
                    : 'HTTP')
          stage = bar.value = 3
          updateTime()
          show(result)
          if (
            fallback &&
            !usingCloud &&
            v.lang === 'go' &&
            !result.ok &&
            /timeout running program/i.test(result.err)
          )
            fallback.hidden = false
          if (browserPython && !backup) {
            // Skip speculative startup if the learner immediately leaves the lesson.
            setTimeout(() => {
              if (active && !job && attempt === serial)
                BrowserPython.warm(editor.read() === v.code ? key : undefined)
            }, 200)
          }
        }
      } catch (e) {
        if (job === ctrl) {
          const reason = String(e.message).slice(0, 220)
          const tip = /HTTP 429/.test(reason)
            ? '執行服務暫時限制請求（HTTP 429）。' +
              (e.delay > 12000
                ? '請等 ' + Math.ceil(e.delay / 1000) + ' 秒再執行。'
                : '請稍候再執行，避免連續重送。')
            : !navigator.onLine
              ? '瀏覽器目前離線，無法連上執行服務。恢復網路後再試，草稿仍在本分頁。'
              : /Failed to fetch|NetworkError|Load failed/i.test(reason)
                ? '無法連上執行服務。請確認網路與瀏覽器連線設定，稍後再試。'
                : '無法完成執行。' + reason
          const advice = e.retries
            ? ' 已重試 ' +
              e.retries +
              ' 次。' +
              (usingCloud ? '請稍後再連線。' : '請稍後再試，或改用下方的 Binder。')
            : ''
          const stopInfo =
            typeof e.confirmed === 'boolean'
              ? ' 未取得原工作結果，未重送程式。' +
                (e.confirmed ? 'Binder 已確認工作停止。' : '未收到停止確認，原工作可能仍在執行。')
              : ''
          inform(tip + advice + stopInfo, 'bad')
          if (fallback && !usingCloud) fallback.hidden = false
          // Never suggest a second submission when a Binder job may be running.
          if (usePlay && usingCloud && stage === 1) usePlay.hidden = false
          if (innerWidth < 820)
            (fallback && !fallback.hidden ? fallback : status()).scrollIntoView({ block: 'nearest' })
        }
      } finally {
        clearTimeout(timeout)
        if (job === ctrl) {
          meterEnd()
          job = null
          buttons(false)
        }
      }
    }
    $('#execute').onclick = () => run()
    if (fallback) $('#useBinder').onclick = () => run(true)
    $('#stopRun').onclick = () => cancel()
    const shortcut = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter' && !e.isComposing) {
        e.preventDefault()
        e.stopPropagation()
        if (!e.repeat) run()
      }
    }
    m.addEventListener('keydown', shortcut, true)
    closing = () => {
      active = false
      clearTimeout(freshness)
      window.removeEventListener('focus', checkFreshness)
      clearInterval(tick)
      if (browserPython) BrowserPython.release()
      if (stream) RustStream.release()
      abortWarm()
      stop()
      editor.destroy()
      editor = null
      m.removeEventListener('keydown', shortcut, true)
      m.removeEventListener('close', onclose)
      closing = null
    }
    const onclose = () => {
      if (!m.open) closing?.()
    }
    m.addEventListener('close', onclose)
    for (const b of m.querySelectorAll('[data-switch]'))
      b.onclick = () => {
        if (key !== b.dataset.switch) open(b.dataset.switch)
      }
    if (switching) m.querySelector('[data-switch][aria-pressed="true"]')?.focus({ preventScroll: true })
    m.scrollTop = 0
  }
  function attach(id, tab) {
    const k = id[0] === 'c' || tab === 'src' ? id : id + tab
    const file = items[k]
    if (!file || (id[0] === 'c' && !['read', 'demo'].includes(tab))) return
    const bar = $('#page .toolbar div') || $('#page .reader .bar')
    if (!bar) return
    const button = document.createElement('button')
    button.className = 'try'
    button.dataset.studio = k
    button.innerHTML = I('play', 15) + '編輯執行'
    button.onclick = () => open(k)
    bar.prepend(button)
    if (!privateHost) {
      if (file.cloud || LessonSpeed.kind(k) === 'native' || (file.lang === 'go' && LessonSpeed.wasm(k)))
        HarborOnline.mount(bar.closest('.toolbar') || bar, () => {
          if (LessonSpeed.kind(k) === 'native') preferNative = true
          if (file.lang === 'go') goBinder = true
        })
      const prepare = () => {
        if (file.lang === 'go' && !file.cloud && !navigator.connection?.saveData)
          RunIO.preconnect('https://play.golang.org')
        if (LessonSpeed.kind(k) === 'python') BrowserPython.warm(k)
        else if (LessonSpeed.wasm(k)) LessonSpeed.warm(k)
        else if (file.cloud || LessonSpeed.kind(k) === 'native') HarborOnline.connect()
      }
      button.addEventListener('pointerenter', prepare, { once: true })
      button.addEventListener('focus', prepare, { once: true })
      if (LessonSpeed.wasm(k) && !load(k).code) prepare()
      else if (LessonSpeed.kind(k) === 'python')
        setTimeout(() => {
          if (button.isConnected) prepare()
        }, 80)
    }
  }
  return { attach, open, stash, load }
})()
