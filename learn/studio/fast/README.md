# 原版程式如何在瀏覽器執行

[正式教室](https://jasonchiu1984.github.io/rust-note/#c33/read) · [93 題改寫實測](EDIT93.md) · [97 題原版實測](REPORT.md) · [操作說明](../README.md)

在 c33 將第一筆輸入改成 `A,2`。保留「原版在本機執行」再跑一次，就能看到 `OK A 2`。接著在程式裡多加一行註解。下一次執行會使用選定的遠端服務，因為編輯區已經和建置時的原始碼不同。Go 修改版目前預設使用 Binder，亦可切換為 Go Playground。

## 執行決策

```mermaid
flowchart TD
    A[按執行] --> B{哪種範例}
    B -->|50 個 Rust 或 SQL、29 個 Go| C{勾選本機且原始碼完全一致}
    C -->|是| D{教材、來源和程式檔摘要通過}
    D -->|是| E[以本次參數建立新 WASI 實例]
    D -->|否| F[官方 Playground 重新編譯]
    C -->|否| L{Go 選用 Binder}
    L -->|是| M[依當前程式及輸入重新編譯]
    L -->|否| F
    E -->|環境無法啟動| F
    B -->|14 個 Python| G{原版且預設輸入}
    G -->|是| H[重用或初始化隔離環境]
    G -->|否| I[新建一次性 Worker]
    B -->|4 個鎖與執行緒測試| J{選用 Binder}
    J -->|否| F
    J -->|是| K[啟動或重用教室並執行九項測試]
    K -->|送出前啟動失敗且讀者選擇切換| F
```

- **編譯與校驗**　[build.py](build.py) 依前一次 [timings.csv](../timings.csv) 的未改善清單決定入口。79 個入口共用 46 個編譯檔，壓縮後合計約 6.8 MiB。只取用本次課程需要的檔案。SHA-256 用於識別版本並防止載錯檔案。若有人同時改掉網頁、清單和檔案，這個檢查無法保證來源可信。
- **執行隔離**　[runtime.js](runtime.js) 以檔案摘要為鍵保留最多 12 個編譯模組。瀏覽器從 Pages 讀取 gzip 時可同步解壓縮、編譯和驗證。每次按執行，[worker.mjs](worker.mjs) 都會建立新的記憶體、虛擬檔案樹與輸出串流。編譯檔無法啟動時，編輯器會改送官方服務。程式正常回報的錯誤會直接呈現。
- **平台差異**　Go 一般程式以入口名稱選擇函式，執行前會移除這個內部參數。s50go 和 s51go 另用 Go 測試執行檔。Rust 的六個業務測試用虛擬目錄 `/tmp`，單執行緒執行。涉及原生 SQLite 檔案鎖與執行緒的九個測試仍在原生系統執行。瀏覽器 WASI 的整數指標寬度、時鐘、檔案與排程語意可能有別於主機。要比較平台，取消勾選「原版在本機執行」。
- **Python**　只有清單內 14 題的原始程式和預設輸入可重用隔離環境。每次建立獨立的主模組，執行後還原串流和命令列，清理程式檔及行號快取。修改或自訂輸入會交給一次性隔離環境。若日後變更這 14 題，須重新確認匯入模組與檔案沒有跨題副作用。
- **Binder**　[伺服器](../../../binder/harbor_lab.py) 最多等候 6 秒，快速完成的工作直接在 POST 回傳結果。較久的工作由 GET 沿用同一編號查詢。教室只在使用者要求時啟動，不在背景保活。網站固定使用 [4c092dc](https://github.com/JasonChiu1984/rust-note/commit/4c092dc7eb2d2d18fb46af3aa92fe11f82cc7523) 的映像來源。

## 更新編譯檔

適用於維護者。從儲存庫根目錄操作。本次使用 Rust 1.90.0、Go 1.24.6、WASI SDK 25、Python 3.12 和 npm。請先設定 `WASI_SDK_PATH` 為 SDK 的絕對路徑，使用獨立的空白建置目錄。重新產生教材後同步重建，避免將舊的程式檔配上新清單。

```sh
rustup target add wasm32-wasip1
export BUILD_DIR="$(mktemp -d)"
export CARGO_TARGET_DIR="$BUILD_DIR/target"
python3 learn/studio/fast/build.py rust go publish
cd learn/studio/fast
npm ci
./node_modules/.bin/esbuild worker.mjs --bundle --minify --outfile=worker.js
```

發佈前請檢查 97 題來源、原始測試、編譯產物、[Rust 標準庫](RUST-LIBRARY.html)、[Rust 套件](CRATES.txt)、[Go](GO-LICENSE.txt) 及 [WASI shim](WASI-LICENSE.txt) 的授權。更換依賴後應同步更新聲明。對舊網頁仍在使用的雜湊檔，應等快取更新後再清理。

## 複查量測

從儲存庫根目錄執行。第一行離線檢查現有證據。其餘指令會連線至正式站，需有 Python Playwright 和位於 PATH 上的 Chromium。使用新資料夾存放另一輪結果。每次只送一組，避免造成公共服務負擔。

```sh
python3 learn/studio/fast/verify.py
python3 learn/studio/fast/audit97.py 1 /tmp/harbor-run
python3 learn/studio/fast/recheck.py /tmp/harbor-default.jsonl --playground
python3 learn/studio/fast/recheck.py /tmp/harbor-native.jsonl --native-only
python3 learn/studio/fast/check_inputs.py
```

第一組包含 c2 到 c6。可在 [audit97.py](audit97.py) 查詢其餘分組。第 20 組會啟動 Binder。工作階段的私人憑證只留在瀏覽器，複查檔不應保存它們。
