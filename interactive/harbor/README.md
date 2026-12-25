# Harbor｜Rust 實戰筆記與庫存訂單專案

[本次 20 項獨立複驗報告](../Report.html) 收錄原版分數、實測與修訂紀錄。原第五版校閱另行保留。

第五版新增 [Rust 模組實作手冊](modules/Modules.html) 與 [三語程式執行指南](modules/README.md)。共 12 個單元，涵蓋 src 全部檔案及 36 支對照實驗。各單元的三語實驗請從 modules 目錄執行。第五版另有 [20 項校閱紀錄](modules/Review20.html)、[逐輪原始分數](modules/Scores.csv) 與 [自動驗收和反例](modules/Checks.md)。

第四版包含 [20 領域評閱與複評報告](ExpertReview20.html)、[六項分數明細](ExpertScores.csv) 及 [驗證結果](evidence/Checks.md)。閱讀時請保留 atlas 與 Rust.html 的相對位置，才能沿著每組的遷移推演進入主冊。本版使用 1 項單元測試和 32 項 Linux 整合測試。Unix 專屬路徑測試在其他平台會略過。下文舊有 Review 檔保留當時的版本紀錄。

用瀏覽器開啟 [Rust.html](Rust.html)，不需連線即可閱讀、搜尋、查看雙圖與展開解答。若預覽工具限制腳本，請先下載再用本機瀏覽器開啟。第 00 節提供 API 表、狀態機與實際數值。第 01–14 節各有一個獨立可執行範例。第 15–31 節每節對應一份專案檔案。第 32–41 節用三種語言做相同練習，第 42–44 節進入遷移、對帳和故障注入。第 45 節自動驗收 HTTP，第 46 節提供改作與驗收標準。[校閱紀錄](Review.md) 列出兩輪複評分數、修訂及驗證結果。

## 51 組三語可執行教材

新增 [完整三語實驗室](atlas/Atlas.html) 與 [執行指南](atlas/README.md)。51 組皆有 Python、Go、Rust 程式、雙圖、逐行解說和常見錯誤。請進入 atlas 目錄執行其中的命令，再回到本層進行 Harbor 專案。下方 Review.md 及舊版教材中的評分屬前一版，三語實驗室另附[獨立校閱紀錄](atlas/Review.md)。

## 從 Python 或 Go 開始

- [51 組語法速查與 14 組行為比較](Syntax.md) 也收錄於 HTML 第 00–14 節。速查片段供對照，逐列完整可執行程式在三語實驗室，進階移植實驗在第 32–40 節。每份完整檔案有架構圖和流程圖。
- Python 路線先讀 02、03、06，再比較 32 和 34、35 和 37、38 和 40。Go 路線先讀 04、08、11，再比較 33 和 34、36 和 37、39 和 40。
- 核心驗證用 `sh verify.sh`。三語比對另需 Python 3.11+、Go 1.21+，請在本目錄執行 `python3 migration/verify.py`。個別 Go 範例用 `go run migration/parse/main.go` 等檔案路徑執行，外層 migration 目錄沒有 Go 模組。Python 只用標準函式庫。前兩項測試命令互補，語法表的通用測試範例不會取代專案驗證器。
- 驗證器會比對每個實作的 28 筆解析、169 筆雙品項、75 筆佇列結果和空輸入，每種語言合計 272 列。後兩組使用受控格式，請勿直接餵入未驗證的生產資料。所有指令在有 Rust 工具鏈與 C 工具鏈的環境執行。

## 快速起步

請用虛構資料。需有 rustup、C 編譯工具鏈、POSIX shell 及 curl。Linux 可裝 build-essential，macOS 可裝 Command Line Tools，Windows 建議 WSL。Rust 版次為 2024，工具鏈由 rust-toolchain.toml 選用 1.90.0。Cargo.lock 是套件版本清單。壓縮檔不含編譯器、第三方套件快取或建置產物。

1. 在含 Cargo.toml 的目錄執行 `rustup toolchain install 1.90.0 --profile minimal --component rustfmt,clippy`。首次建置前連線執行 `cargo fetch --locked`。
2. 執行 `cargo run --locked --example e01`，應顯示 Some(1000)。執行 `sh verify.sh` 依序檢查格式、Clippy、整合測試與 14 個範例。
3. 終端機 A 執行 `cargo run --locked`，保持服務運行。僅監聽 127.0.0.1 的 3100 埠。只有未設定 HARBOR_DB 時才預設使用當前目錄的 harbor.db。Unix 下可保留非 UTF-8 的檔名。
4. 終端機 B 在相同目錄執行 `sh demo.sh`。若要自動檢查請改為執行 `python3 tests/demo_check.py`，兩者擇一，均需全新示範庫。從全新資料庫開始，應得到六筆流水，A 的可用量為 7、預約量為 0、售出量為 3。
5. 執行 `cargo run --locked -- snapshot 4`，A 在第 4 筆流水時仍預約 3 件。執行 `cargo run --locked -- audit` 應得到 ledger balanced。回 A 按 Ctrl+C 停止服務。

若想重新開始，請讓兩個終端機都以 HARBOR_DB 指向同一個全新檔案，保留原來的資料。示範中的 R1、R2、O1 為固定單號，在同一資料庫重送不會重複入帳。

## v2 與資料升級

新建資料庫會直接建到 v2。在已跑完示範的全新庫執行 `cargo run --locked -- committed 3` 應回傳 through 為 2。比較 `cargo run --locked -- snapshot 3` 可以看出逐行回放會切入多品項交易。v2 的 audit 另外從收貨及訂單重建預期流水。

使用前版 v1 檔案時，先停止所有寫入程序並做可還原的一致備份。先對備份副本演練，以 HARBOR_DB 指定路徑，執行 `cargo run --locked -- upgrade` 和 `cargo run --locked -- audit`，核對升級前後庫存及末筆流水後，才對原檔執行。upgrade 會寫入資料庫，請保留升級前的備份，勿讓舊程式寫入 v2。舊版只能保證升級時的末筆為完整狀態，因此更早的正序號無法查 committed。第 42 節有細節。可先執行 cargo test --locked --test integrity restore_v1_after_trial_upgrade，在暫存目錄建立練習用庫與備份並驗證復原。

## 使用範圍

練習重點包括跨模組 Rust、同步與非同步整合、SQLite 寫入交易、冪等操作、限流、逾期處理與對帳。單機教學版未實作登入、租戶隔離或公開部署所需的安全措施。請勿使用實際客戶資料或對外公開服務。流水快照按事件序號切分，可能停在一筆多品項交易中間。教學用資料庫以新建空檔為準。
