# 程式實作與執行環境

[93 題實測與逐題評分](fast/EDIT93.md)

開啟 [Rust 所有權](https://jasonchiu1984.github.io/rust-note/#c2/demo)，在 `e02.rs` 按「編輯執行」。把第 6 行的 3 改為 17，按 Ctrl+Enter 或 ⌘+Enter。結果應是 `TEA-01 × 17`。再把最後一行的 `{sku}` 換成 `{raw}`，看編譯器指出哪裡移動了字串，按行號回到編輯器。可以用復原鍵回上一步，也可按「還原範例」清除該分頁的修改。

編輯器支援搜尋、行號、語法上色、複製與下載。草稿依入口和語言分開，通常可在同一分頁重整後接續。關閉瀏覽器前請下載要保留的修改。編輯不會改寫教材、預測答案或其他檔案。跑模組時可選教材案例，或直接改命令列參數。狀態顯示「執行成功」表示執行器正常結束，請另核對結果是否符合需求。

## 選擇執行方式

| 情境 | 執行位置 | 注意事項 |
|---|---|---|
| Python 單檔 | 瀏覽器內的 Pyodide 0.27.7 | 第一次需從 jsDelivr 載入 WebAssembly。14 題使用原始程式及預設輸入時，可重用隔離環境 60 秒。修改後會使用獨立 Worker。頂層 asyncio.run 轉交瀏覽器事件迴圈。 |
| 勾選「原版在本機執行」 | 瀏覽器內的 WebAssembly | 50 個 Rust 與 SQL 範例和 29 個 Go 範例。可換輸入或參數。修改程式或取消勾選時，請依編輯器標示選擇遠端服務。若本機載入失敗，會改用官方 Playground。 |
| Go 單檔 | play.golang.org 或 Binder | 有「Go 遠端編譯使用 Binder」的 29 題預設用 Binder 編譯修改版，取消勾選可使用 Go Playground。標準輸入和參數由啟動函式準備。第 50、51 組執行真正的 Go 測試。 |
| Rust 單檔與部分整合測試 | play.rust-lang.org，stable，edition 2024 | 同一題可重用串流連線。程式會附上必要的原始模組、SQL、測資。平台套件版本可能比 Cargo.lock 新。 |
| 需要 CGO、Axum、外部程序或本機 TCP | [Binder](https://mybinder.org/) 單人臨時環境 | 在教材內按「執行」即可。首次建置可能需要幾分鐘，服務額滿時請稍後重試。 |

按下「執行」才會送出目前的程式、參數和輸入。請勿輸入機密、金鑰或未公開的程式，也不要執行來源不明的程式。停止一般 Python 範例會銷毀 Worker。停止遠端工作會中止等待，Binder 另會嘗試終止工作程序，斷線時服務端可能持續到時限。

## 修改後的執行方式

- **Rust**　同一個編輯器可沿用 Rust Playground 的連線。按執行才會送出原始碼。編譯訊息與第一筆輸出可以先顯示，成功與否要等伺服器回傳結束狀態。若要放棄目前的遠端狀態，關閉再開啟編輯器。連線在閒置 45 秒後關閉。對方可能提前回收執行環境，請勿依賴檔案跨次保留。
- **Go**　修改前可勾選「原版在本機執行」。有 Binder 選項時，修改後第一次執行要準備教室，建議提前啟動。若選用 Go Playground 時收到 timeout running program，可用下方按鈕換到 Binder。送出前請先移除機密。
- **Python**　原版使用預設資料時，若瀏覽器資源許可，程式會在背景準備一個空白 Worker。每份修改過的程式和自訂輸入均在一次性環境中執行。

## 等待時可以做什麼

1. 讀題時可先按「先啟動 Binder」。這一步不會送出程式。在完整專案編輯器內也可以按「先啟動教室」。等候時可以修改程式。按「執行」會沿用這次啟動，若再修改，頁面取消排程並保留預熱，請重新按「執行」。教室啟動期間若關閉編輯器，頁面會停止等待。已啟動的教室可供同一分頁的其他題目使用。
2. 進度條依序代表準備、執行、整理輸出。秒數從本次啟動或執行開始計算。編譯器在遠端工作時只能回報所處階段，無法預估剩餘時間。閒置滿一分鐘後會先確認教室連線，服務回收教室時會嘗試重建一次。
3. 單檔環境連線失敗時，可以按「改用 Binder 執行」。這會把編輯區、參數和輸入送到公開服務，Python 也會從瀏覽器切換為原生 Python。完整的 Rust 專案可能跑更多測試。重新按一般「執行」會回到原本的服務。
4. 如果顯示「執行失敗」及編譯訊息，先看「如何排查」。語法、斷言和程式本身逾時都不會觸發自動重跑。若停止確認未送達，請留意原工作可能仍在執行。

[93 題改寫實測](fast/EDIT93.md) ｜ [97 題加速前後比較、驗證紀錄與評分](fast/REPORT.md) ｜ [前一輪全站計時與重試上限](PERFORMANCE.md)

在 [SQLite 完整性測試](https://jasonchiu1984.github.io/rust-note/#m12/src) 等四個入口，預設使用 Rust Playground。若要反覆驗證檔案鎖及八執行緒競爭，按「先啟動教室」或勾選「使用 Binder 執行 9 項測試」。教室可在這個分頁共用。如果啟動失敗，按「改送至 Rust Playground 執行」即可切換。

## 用完整專案做一次實驗

1. 在 [Modbus TCP](https://jasonchiu1984.github.io/rust-note/#field/l04) 按「連線實作」和「執行」。模擬站收到功能碼 03 後傳回一個暫存器，封包最後兩個位元組是 `00 fd`，十進位 253，換算為 25.3 °C。
2. 把 `3, 2, 253` 改成 `3, 2, 375` 再執行。檢查回覆是否以 `01 77` 結尾，溫度是否變成 37.5 °C。把 `start = 0` 改成 `start = 1`，此時會收到例外碼 02。按「還原範例」可以從頭開始。
3. 在 [Go 交易檢查](https://jasonchiu1984.github.io/rust-note/#m03/go) 按「編輯執行」。換一個參數，對照 SQLite 實際接受或拒絕的結果。再到 [HTTP 測試](https://jasonchiu1984.github.io/rust-note/#c28/read) 執行六項整合測試。這些工作會沿用同一分頁的教室。

GitHub Pages 提供編輯器，Binder 在雲端建置 [鎖定的教材版本](../../binder/Dockerfile)。每次複製乾淨的專案，只替換當前檔案。資料庫和其他課的草稿不會合併進來。編譯快取與教室會保留至服務回收。請勿把同一教室當成隔離不可信程式的沙箱。閒置後若教室被回收，再按一次「執行」即可重連。回環網路只在臨時環境內，無須開放自己的連接埠。

每份請求上限 128,000 位元組，含 UTF-8 編碼的 JSON 欄位。標準輸出與標準錯誤各限 96,000 位元組，工作上限 150 秒。前端等待含環境建置最多 15 分鐘。Cargo 和 Go 只使用預載的相依套件。若要更換工具鏈，或遇到公共服務長時間無法使用，可以選用下方的私人教室。

## 單檔環境的差異

- [三語第 24 組](https://jasonchiu1984.github.io/rust-note/#s24/rs) 可切換同一題的三種語言。第 44、45 組會建立教材的 zone.txt。第 50、51 組核對實際測試報告。
- [輸入遷移](https://jasonchiu1984.github.io/rust-note/#c32/read) 可自行填寫多行標準輸入。Rust 以記憶體 Cursor 提供資料。Go 使用暫存檔作為標準輸入。這些轉接針對教材原有的讀取方式。
- 在 Rust Playground 編輯部分 Harbor 核心時，執行器把模組合併成單一 crate，執行前六個業務測試或九個完整性測試。診斷原文使用組合後的行號，附加檔案中的錯誤不一定能跳回編輯區。要重現完整測試與原始檔行號，請用私人環境。
- [第五組實驗](https://jasonchiu1984.github.io/rust-note/#field/l05) 的「連線實作」會在 Binder 啟動 OPC UA 模擬站。五個新實驗的三語資料處理程式在兩個網站皆採上表的單檔方式，依畫面的執行器標示為準。

## 選用私人教室

1. 開啟 [GitHub Codespaces](https://codespaces.new/JasonChiu1984/rust-note)，保留儲存庫的開發容器設定。需要個人帳戶，可能計入帳戶用量。也能在已安裝 Python 3.10+、Docker 與 BuildKit 的電腦上開啟這份儲存庫。
2. 在專案根目錄執行下列命令，第一次會下載官方映像、Rust 相依套件和 asyncua，請預留數 GB 空間。

```sh
sh learn/studio/start.sh
```

3. 保持 8787 為私人連接埠，開啟終端機列出的網址。本機預設為 http://127.0.0.1:8787/ 。在網址後接原課程的雜湊路徑，例如 `#m03/go`。按「編輯執行」，貼入終端機配對碼。公開頁與私人網址的儲存區各自獨立，修改過的程式請自行複製過去。
4. 選「執行」。每次只替換一個檔案，其他檔案取自建置時的教材。專案原始檔會執行對應測試，demo 會先在容器啟動 Harbor。工業通訊的範例只連同一容器內的模擬設備。結束時按 Ctrl+C 並停止 Codespace。

私人教室是單人開發工具。不要把它當成公開程式執行服務。配對碼由伺服器啟動時隨機產生，重啟後失效。伺服器檢查來源、配對碼、教材鍵與輸入長度。每次新建容器，以非 root 使用者離線執行，沒有掛載主機檔案或 Docker socket。每次至多 2 CPU、2 GiB 記憶體、160 個程序、150 秒執行時間。容器非虛擬機器，僅執行自己確認過的程式。

## 更新與測試

[最近一次逐題實測](AUDIT.md) 包含各題分數、診斷行號與重跑命令。

```sh
python3 learn/build.py
python3 learn/studio/catalog.py
python3 learn/test_site.py
python3 learn/acceptance/run.py
```

編輯器使用預先打包的 [CodeMirror](https://codemirror.net/)，授權見 [LICENSES.txt](LICENSES.txt)。變更 editor.mjs 後，於本目錄以 `npm ci` 安裝鎖定版本，再執行 `npx esbuild editor.mjs --bundle --minify --outfile=editor.js`。更新套件時請同步重建授權清單。

`python3 learn/studio/check.py` 會比對 263 個入口及程式來源，測試重載和還原。加上 `--live` 可指定 GitHub Pages，`--online` 才會啟用真實線上執行。「binder」核對 26 個原始案例。「changes」修改暫時草稿，檢查通訊回覆、故意產生的錯誤、跳行與自訂 Go 參數。下列指令只使用公開教材。請先挑少量案例，避免頻繁呼叫外部服務。

```sh
python3 learn/studio/check.py --live --online s24go s24rs s24py
python3 learn/studio/check.py --online binder
python3 learn/studio/check.py --online changes
python3 learn/studio/check.py --online l01rs l02py l03go l04py l05rs
```

`learn/studio/paths.json` 是 Binder 和私人容器共用的檔案清單。`catalog.py` 從同一批來源重新產生這份清單和網頁的 `catalog.js`。修改容器支援的檔案後，請重新建置 Docker 映像。

更新 Binder 所用的教材、路徑表或執行器時，先推送新版程式，再把 `binder.js` 的 `revision` 設為該次完整提交雜湊。使用 `check.py --online binder` 驗收全部 26 項，確認可建置及執行後再發布。請勿在站台保存任何啟動憑證。
