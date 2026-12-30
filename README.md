# Rust 實戰筆記 · Harbor

**[開啟互動教室](https://jasonchiu1984.github.io/rust-note/)**　｜　[所有權演示](https://jasonchiu1984.github.io/rust-note/#c2/demo)　｜　[三語對照](https://jasonchiu1984.github.io/rust-note/#s01)　｜　[訂單實驗室](https://jasonchiu1984.github.io/rust-note/#lab)

收貨 10 件，預約 3 件，再重送同一張訂單，庫存會剩下 7 件還是 4 件？本教材從 Rust 所有權、錯誤處理與資料型別出發，逐步追到 HTTP 請求、資料庫交易與重送保護。

**[下載原版離線教材](Rust-Offline.zip?raw=true)**　｜　**[查看 Rust 專案原始碼](interactive/harbor/src)**　｜　**[查閱三語語法速查表](interactive/harbor/Syntax.md)**

## 線上程式實作

開啟 [Python](https://jasonchiu1984.github.io/rust-note/#s24/py)、[Go](https://jasonchiu1984.github.io/rust-note/#s24/go) 或 [Rust](https://jasonchiu1984.github.io/rust-note/#c2/demo)，按「編輯執行」修改程式，再按 Ctrl+Enter 或 ⌘+Enter。執行後可查看輸出、原始診斷和中文排錯建議。

全部 **263 個範例**都能在網頁直接執行。Python 單檔用瀏覽器。50 個 Rust 與 SQL 範例、29 個 Go 範例可直接在瀏覽器執行原版。改寫 Rust 後可在編譯期間看到 Rust Playground 的即時輸出。上述 29 個 Go 範例改寫後預設送至 Binder，也能取消勾選改用 Go Playground。另有 26 個需要完整工作區、CGO 或本機連線的範例，按「執行」時會自動啟動 Binder 臨時教室。免安裝、免登入。首次建置可能需要幾分鐘，公共服務額滿時請稍後重試。程式與輸入會交給畫面上標示的執行服務，請勿輸入機密。

在需要原生環境的課程頁按「先啟動 Binder」，可以邊讀題邊準備。開啟編輯器後會沿用同一次啟動。執行區會顯示階段、秒數與重試狀態。遇到外部服務中斷時，請看[備援操作](learn/studio/README.md#等待時可以做什麼)與[93 題修改後的編譯與診斷實測](learn/studio/fast/EDIT93.md)。

[逐題校閱與驗收紀錄](learn/studio/AUDIT.md) 收錄 263 個範例的原版、修改版與錯誤診斷，另含 225 組教材變更實測。

試試 [Harbor HTTP 測試](https://jasonchiu1984.github.io/rust-note/#c28/read)、[Go 與 SQLite](https://jasonchiu1984.github.io/rust-note/#m03/go) 或 [OPC UA 連線實作](https://jasonchiu1984.github.io/rust-note/#field/l05)。詳見[操作說明與使用限制](learn/studio/README.md)。

| 實驗 | 實作內容 |
|---|---|
| [網路爬蟲](https://jasonchiu1984.github.io/rust-note/#field/l01) | 抓取練習索引，解析站內連結和去除重複路徑 |
| [股市資料](https://jasonchiu1984.github.io/rust-note/#field/l02) | TWSE 2330 收盤資料、漲跌幅、三日均線 |
| [天氣分析](https://jasonchiu1984.github.io/rust-note/#field/l03) | 臺北逐時預報、溫度區間與累計降水 |
| [Modbus TCP](https://jasonchiu1984.github.io/rust-note/#field/l04) | 功能碼 03、MBAP、例外回覆與本機讀取 |
| [OPC UA](https://jasonchiu1984.github.io/rust-note/#field/l05) | ACK 封包、名稱空間、節點讀取、品質與時間戳記 |

## 互動教室

下載儲存庫的 ZIP 並完整解壓，雙擊根目錄的 `index.html` 即可上課。要使用靜態版與 PDF，請開啟 `library.html`。若行動裝置的檔案預覽限制 JavaScript，請在電腦的瀏覽器開啟互動版。

- 在「所有權與移動」按下一步，沿著第 6、8、9 行觀察商品代碼的擁有者。想知道何時觸發 E0382，可以先試隨堂練習。
- 用左上角的書名選單切換三冊。搜尋 `hold` 可以直接進到訂單模組的逐行解說。按 Ctrl K 或 ⌘ K 開啟搜尋。
- 在「實驗室」先送出 B 五件的請求，檢查 A 有沒有被扣除。再改為四件，測試重送與第 160 秒的到期邊界。網頁用瀏覽器模擬交易規則，實際資料庫測試請見下方。
- 110 課各有一道測驗。第一次答錯會出現提示，重試後可讀解析。筆記、收藏與進度保存在目前瀏覽器，可從「我的筆記」下載文字備份。
- 在[三語輸出預測](https://jasonchiu1984.github.io/rust-note/#s24/rs)填入每行結果，核對第一個差異。最後兩組改為預測測試數。
- 在[交易回放](https://jasonchiu1984.github.io/rust-note/#lab)選第 3 筆，比較逐筆讀取和只讀已提交交易時的 A 庫存。

### 維護網站

網站可從子目錄提供服務，使用靜態檔案與雜湊連結。GitHub Pages 目前從 `gh-pages` 的 `/ (root)` 發布。以 `main` 維護教材，驗收後執行 `git push origin main:gh-pages` 同步發布。編輯講義或題庫後，從儲存庫根目錄執行下列命令，並將重新產生的 `learn/content.js` 一起提交。建置時使用 Python 3.12。

```sh
python3 -m pip install lxml==6.1.1 Pygments==2.21.0
python3 learn/build.py
python3 learn/studio/catalog.py
python3 -m http.server 8000 --bind 127.0.0.1
```

開啟 http://127.0.0.1:8000/ 即可使用。下面兩組測試會自行啟動本機服務。若要檢查已發布的 GitHub Pages，請在測試指令後加上 `--live`。

```sh
python3 -m pip install playwright pymupdf
python3 -m playwright install chromium
python3 learn/acceptance/run.py
python3 learn/test_site.py
```

[26 個免安裝範例與 20 項線上校閱](learn/studio/ONLINE.md) · [前一版編輯器校閱](learn/studio/REVIEW.md) · [互動教室複驗](learn/RECHECK.md) · [初次校閱](learn/REVIEW.md)

## 開始閱讀

手機可以直接選下方 PDF。電腦若要閱讀網頁版，請下載離線教材、完整解壓，再用瀏覽器開啟原版壓縮檔內的 `index.html`。GitHub 預覽 HTML 時會顯示原始碼。網頁版三冊皆可在停用 JavaScript 時閱讀。

| 教材 | 內容 | 實作指南 |
| --- | --- | --- |
| [Rust 實戰筆記 · 113 頁](Rust-main.pdf) | 47 節，從型別、借用、生命週期到測試與服務整合 | [執行主專案](interactive/harbor/README.md) |
| [Python、Go 轉 Rust · 214 頁](Rust-atlas.pdf) | 51 組三語對照，153 份可執行範例，含架構圖、流程圖、逐行解說與常見錯誤 | [執行語法範例](interactive/harbor/atlas/README.md) |
| [讀懂一張訂單 · 251 頁](Rust-modules.pdf) | 12 個 Rust 與 SQL 模組，36 份三語實驗，從訂單驗證追到歷史稽核 | [執行模組實驗](interactive/harbor/modules/README.md) |

## 第一個三語練習

從儲存庫根目錄執行下列命令。建議使用 Python 3.11+、Go 1.24+、Rust 1.90.0 與 C 連結工具鏈。Cargo 首次建置時需要網路。

```sh
cd interactive/harbor/atlas
python3 s01/main.py
go run ./s01
cargo run --quiet --locked --example s01
```

三個程式都會印出 `3`。比較 [Python 的 Final](interactive/harbor/atlas/s01/main.py)、[Go 的 const](interactive/harbor/atlas/s01/main.go) 和 [Rust 的 let](interactive/harbor/atlas/examples/s01.rs)，試著在輸出前重新賦值，觀察各語言在什麼時候會拒絕這項操作。

## 驗證訂單交易

從儲存庫根目錄執行以下測試。第二個品項庫存不足時，第一個品項的扣減也必須回滾。

```sh
cd interactive/harbor
cargo test --locked --test business rollback_all_lines
```

對照 [訂單邏輯](interactive/harbor/src/orders.rs)、[交易處理](interactive/harbor/src/db.rs) 與 [整合測試](interactive/harbor/tests/business.rs)。完整三語模組實驗另需 Python 3.12+、Go 1.24.6+、CGO 與 SQLite，請先閱讀各冊的實作指南。

## 互動版與校閱紀錄

[原始碼與互動版壓縮檔](Source.zip?raw=true) 包含原教材與校閱證據。下載並解壓後，從 `Report.html` 所在資料夾進入 `harbor/Rust.html`。互動版的搜尋、切換語言與展開解答需要啟用 JavaScript。

- [20 項複驗分數](interactive/Scores.csv) 與 [驗證說明](interactive/evidence/README.md)
- [模組測試與反例](interactive/harbor/modules/Checks.md)
- [語法範例校閱紀錄](interactive/harbor/atlas/Review.md)

網頁、PDF 和壓縮檔是本次修訂的快照。修改範例原始碼後，這些檔案不會自動更新。
