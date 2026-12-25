# 第五版｜Harbor 模組實作手冊

用本機瀏覽器開啟 [Modules.html](Modules.html)，從左側選題。雙圖是正式檔案的主要關係與指定路徑。逐行頁列出原檔所有實體行和段落索引。三語實驗頁列出輸入、答案、命令和語言差異，另可切換到每個實驗的完整雙圖、程式和逐行解說。除錯頁含常見錯誤和延伸問題。截取程式請用「複製程式」或直接開原檔。程式碼改動不會回寫已封裝的 HTML。

[本次 20 項獨立複驗](../../Report.html)　·　[原第五版 20 項校閱與修訂紀錄](Review20.html)　·　[逐輪原始分數](Scores.csv)　·　[驗證紀錄與三個反例](Checks.md)

## 環境及執行

使用 Linux 或 WSL，Python 3.12 以上，標準庫 sqlite3 需支援 STRICT、JSON 與 ->>，可用 SQLite 3.38 以上並啟用 JSON。Go 1.24.6 以上及 C 編譯工具鏈，Rust 1.90.0 及 rustfmt、Clippy。Python 的 m06 使用 3.12 新增的 autocommit 參數。Go 使用固定版 github.com/mattn/go-sqlite3 v1.14.32，啟用 CGO。Rust 直接引用上一層 harbor，兩個 Cargo.lock 各自使用。初次建置需網路與可寫入的工具快取。請保留上層原始碼及 SQL，單獨複製 modules 會缺少依賴。開發環境實測為 Linux x86_64、Python 3.12.14、SQLite 3.53.1、Go 1.24.6、Rust 1.90.0。

1. 從解壓後的 harbor 目錄執行 `rustup toolchain install 1.90.0 --profile minimal --component rustfmt,clippy`、`cargo fetch --locked`，再用 `sh verify.sh` 驗收正式專案。
2. 進入 `cd modules`，執行 `export CGO_ENABLED=1`、`cargo fetch --locked`、`go mod download`。本冊的三語命令一律從此處執行。主冊驗收須回到上一層。
3. 先用 `python3 verify.py m06`。換成任一 m01 至 m12 可驗單組。然後跑 `python3 verify.py`，應有 66 個案例、198 次通過。最長建置等待 900 秒，實際每次程式執行時限 20 秒。
4. 另以 `python3 extended.py` 執行 3,480 個輸入，含前述 66 個。共 10,440 次比較，不要再加上 198。三支程序各自以指定參數啟動，每次時限 10 秒。腳本會重新建置，使用暫存資料夾，執行時間可達數分鐘。不可開啟 Python 的 -O。完整輸出見 [基本驗收](Results.txt) 和 [擴充驗收](ExtendedResults.txt)。
5. 若要另做靜態檢查，在此執行 `cargo fmt --check`、`cargo clippy --locked --all-targets -- -D warnings`、`go vet ./...`、`go mod verify`。執行 `gofmt -l m*/main.go` 應無輸出。

兩套驗收皆以獨立預期值檢查退出狀態和 UTF-8 標準輸出，要求一行且結尾只有一個 LF。標準錯誤不用於答案比較，m09 的 Rust 例子會正常寫診斷資訊。測試僅針對題目規定的使用範圍。實驗的參數長度和詞法由各題約定，不保證對任意外部資料提供統一的輸入防護。數值掃描使用十進位標準寫法，未窮舉可表達同一數字的各種字串。資料庫均在每次執行時重新建立，不需先啟動 HTTP。

## 手動重現雙品項預約

在此執行 `python3 m06/main.py 5`、`go run -buildvcs=false -mod=readonly ./m06 5`、`cargo run --locked --quiet --bin m06 -- 5`。三者都應印出 `shortage 5 4`。改傳 4 應為 `held 2 0`。回到 harbor 執行 `cargo test --locked --test business rollback_all_lines`，核實正式庫在第二項失敗時沒有訂單或額外流水。詳見[主冊](../Rust.html#c21)。

## 範圍

逐行說明含 src 內全部 9 份 Rust、3 份 SQL 及本冊 36 份 main 檔。測試套件、鎖檔、驗收工具與設定檔屬輔助資料。m01、m02、m04、m05、m06、m07、m09 的 Rust 實驗直接引用專案型別或 API，m03、m11、m12 直接執行正式 SQL，m08 與 m10 重現許可或解析規則。三語以有界輸入對照，不代表完整服務或併發行為在所有平台等價。m08 不驗證取消後鎖定許可的實際生命週期，請另跑 tests/http.rs 中的 saturated_then_recovered。
