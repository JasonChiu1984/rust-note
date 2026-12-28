# 程式實作與執行環境

開啟 [Rust 所有權](https://jasonchiu1984.github.io/rust-note/#c2/demo)，在 `e02.rs` 按「編輯執行」。把第 6 行的 3 改為 17，按 Ctrl+Enter 或 ⌘+Enter。結果應是 `TEA-01 × 17`。再把最後一行的 `{sku}` 換成 `{raw}`，看編譯器指出哪裡移動了字串，按行號回到編輯器。可以用復原鍵回上一步，也可按「還原範例」清除該分頁的修改。

編輯器支援搜尋、行號、語法上色、複製與下載。草稿依入口和語言分開，通常可在同一分頁重整後接續。關閉瀏覽器前請下載要保留的修改。編輯不會改寫教材、預測答案或其他檔案。跑模組時可選教材案例，或直接改命令列參數。狀態顯示「執行成功」表示執行器正常結束，請另核對結果是否符合需求。

## 選擇執行方式

| 情境 | 執行位置 | 注意事項 |
|---|---|---|
| Python 單檔 | 瀏覽器內的 Pyodide 0.27.7 | 第一次需從 jsDelivr 載入 WebAssembly。每次重建獨立 Worker，讀取虛擬檔案。頂層 asyncio.run 轉交瀏覽器事件迴圈。 |
| Go 單檔 | play.golang.org | 標準輸入和參數由啟動函式準備。第 50、51 組執行真正的 Go 測試。 |
| Rust 單檔與部分整合測試 | play.rust-lang.org，stable，edition 2024 | 程式會附上必要的原始模組、SQL、測資。平台套件版本可能比 Cargo.lock 新。 |
| 需要 CGO、Axum、外部程序或本機 TCP | 個人 Codespace 或本機 Docker | 依下面步驟啟動，於私人網址使用相同操作介面。GitHub Pages 只提供靜態檔案。 |

公開頁面按下 Go 或 Rust 執行才會將這份程式、參數和輸入交給該官方平台。請勿輸入機密、金鑰或未公開的程式。停止 Python 會銷毀本次執行區。停止遠端執行會中止瀏覽器等待，服務端可能繼續跑到時限。服務忙碌、更新套件或限制請求都可能造成失敗。

- [三語第 24 組](https://jasonchiu1984.github.io/rust-note/#s24/rs) 可切換同一題的三種語言。第 44、45 組會建立教材的 zone.txt。第 50、51 組核對實際測試報告。
- [輸入遷移](https://jasonchiu1984.github.io/rust-note/#c32/read) 可自行填寫多行標準輸入。Rust 以記憶體 Cursor 提供資料。Go 使用暫存檔作為標準輸入。這些轉接針對教材原有的讀取方式。
- 編輯 Harbor 核心時，公開版把模組合併成單一 crate，執行前六個業務測試或九個完整性測試。診斷原文使用組合後的行號，附加檔案中的錯誤不一定能跳回編輯區。要重現完整測試與原始檔行號，請用私人環境。
- [第五組實驗](https://jasonchiu1984.github.io/rust-note/#field/l05) 的「連線實作」需要私人環境。五個新實驗的三語資料處理程式在兩個網站皆採上表的單檔方式，依畫面的執行器標示為準。

## 啟動私人教室

1. 開啟 [GitHub Codespaces](https://codespaces.new/JasonChiu1984/rust-note)，保留儲存庫的開發容器設定。需要個人帳戶，可能計入帳戶用量。也能在已安裝 Python 3.10+、Docker 與 BuildKit 的電腦上開啟這份儲存庫。
2. 在專案根目錄執行下列命令，第一次會下載官方映像、Rust 相依套件和 asyncua，請預留數 GB 空間。

```sh
sh learn/studio/start.sh
```

3. 保持 8787 為私人連接埠，開啟終端機列出的網址。本機預設為 http://127.0.0.1:8787/ 。在網址後接原課程的雜湊路徑，例如 `#m03/go`。按「編輯執行」，貼入終端機配對碼。公開頁與私人網址的儲存區各自獨立，修改過的程式請自行複製過去。
4. 選「執行」。每次只替換一個檔案，其他檔案取自建置時的教材。專案原始檔會執行對應測試，demo 會先在容器啟動 Harbor。工業通訊的範例只連同一容器內的模擬設備。結束時按 Ctrl+C 並停止 Codespace。

私人教室是單人開發工具。不要把它當成公開程式執行服務。配對碼由伺服器啟動時隨機產生，重啟後失效。伺服器檢查來源、配對碼、教材鍵與輸入長度。每次新建容器，以非 root 使用者離線執行，沒有掛載主機檔案或 Docker socket。每次至多 2 CPU、2 GiB 記憶體、160 個程序、150 秒執行時間。容器非虛擬機器，僅執行自己確認過的程式。

## 更新與測試

```sh
python3 learn/build.py
python3 learn/studio/catalog.py
python3 learn/test_site.py
python3 learn/acceptance/run.py
```

編輯器使用預先打包的 [CodeMirror](https://codemirror.net/)，授權見 [LICENSES.txt](LICENSES.txt)。變更 editor.mjs 後，於本目錄以 `npm ci` 安裝鎖定版本，再執行 `npx esbuild editor.mjs --bundle --minify --outfile=editor.js`。更新套件時請同步重建授權清單。

`python3 learn/studio/check.py` 會比對 263 個入口及程式來源，測試重載和還原。加上 `--live` 可指定 GitHub Pages，`--online` 才會啟用真實線上執行。下列指令只使用公開教材。請先挑少量案例，避免頻繁呼叫外部服務。

```sh
python3 learn/studio/check.py --live --online s24go s24rs s24py
python3 learn/studio/check.py --online l01rs l02py l03go l04py l05rs
```

`learn/studio/paths.json` 是私人容器檔案清單。`catalog.py` 從同一批來源重新產生這份清單和網頁的 `catalog.js`。修改容器支援的檔案後，請重新建置 Docker 映像。
