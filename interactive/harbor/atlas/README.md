# 從 Python 和 Go 動手寫出 Rust

主冊與本冊另有[第四版 20 領域校閱](../ExpertReview20.html)。本冊第三版的[評分與修訂紀錄](Review.md)、[原版驗收](Results.txt)及[變更驗收](VariantResults.txt)隨教材提供。
下載解壓後，用瀏覽器開啟 [Atlas.html](Atlas.html)。內含 51 組題目，153 份可執行程式，306 張向量圖、逐行說明、各語言常見錯誤與 51 道思考題、51 個遷移推演及 75 個可執行的變更情境。可搜尋 API 或切換語言，內容皆內嵌。若檔案預覽器不支援互動，請在本機瀏覽器開啟。手機上圖表可左右捲動。

## 執行環境

在本檔案所在的 atlas 目錄執行。Python 3.11 以上、Go 1.24 以上，Rust 1.90.0 及 C 連結工具鏈。Linux 可使用 build-essential，macOS 可用 Xcode Command Line Tools，Windows 建議 WSL。使用 `python3 --version`、`go version`、`rustc -V` 確認。Go 工具須是 golang 編譯器。建議以 rustup 安裝 Rust，首次使用 `cargo fetch --locked` 下載依賴。Python 和 Go 範例只用標準函式庫。Rust 第 46–49 組用 Tokio，所有組別共享獨立的 atlas/Cargo.toml 和 Cargo.lock。

| 操作 | 命令或檔案 |
|---|---|
| 整批驗收 | `python3 verify.py` |
| Python 第 01 組 | `python3 s01/main.py` |
| Go 第 01 組 | `go run ./s01` |
| Rust 第 01 組 | `cargo run --quiet --locked --example s01` |
| Python 第 51 組 | `python3 s51/main.py` |
| Go 第 51 組 | `go test -count=1 -v ./s51` |
| Rust 第 51 組 | `cargo test --locked --test s51` |

1. 從 01–12 建立基本語法，再做 13–32 的字串與容器、33–43 的型別與錯誤，最後做 44–51 的資源、佇列和測試。
2. 例題各自有完整入口或標準測試入口，可以逐組獨立操作。Python 和 Go 檔案依題號放在 s01 到 s51，Rust 放在 examples 和 tests。第 44、45 組使用同層的 UTF-8 測資 zone.txt，請保留檔案與最後的單一 LF。第 50、51 組是由測試框架執行的完整程式，Go 和 Rust 使用測試命令。
3. 先預測結果，再執行原版。每份程式各有自己的預期輸出或測試條件。verify.py 依 expected.json 逐支比對第 01–49 組的文字行和換行，最後兩組分別要求 1 項和 2 項測試通過。每支命令的時限為 180 秒。首次建置可先完成工具安裝和依賴下載。
4. 完成驗收後再用副本練習變更題。修改副本不會自動更新內嵌教材。輸出檔紀錄為 Linux 實測，其他系統的測試報告格式可能不同。此套驗證不取代外層 Harbor 的整合測試。

## 變更驗收

在本目錄執行 `python3 variants.py`。它從 variants.json 讀取每份程式應替換的片段，先檢查舊片段恰好出現一次。程式只在暫存副本內套用替換，不會改動原始範例。共 75 個情境，涵蓋 51 組。第 13、18、23、41 組的部分變更情境分別為三種語言指定預期輸出。三種語言各跑一次，共 225 次。第 50、51 組故意製造錯誤，必須有非零結束碼及特定測試名稱的失敗訊息才視為通過。第 50 組另核對實際值 7、預期值 8。第 51 組還確認零值案例仍通過，失敗的只有普通加法案例。完整紀錄見 VariantResults.txt。思考題會談到可能卡住或無法編譯的情況，只有標示「變更驗收」的項目才屬於自動執行範圍。

兩套驗收都以文字模式讀取結果，會將 CR、LF 或 CRLF 行尾統一處理，仍會區分多餘空白、空行及缺少最後換行。第 01–49 組的自動比對限標準輸出和成功結束碼，不檢查所有可能輸入。測試工具與設定是額外輔助檔，逐行教材的範圍為各組三份主程式或測試程式。
