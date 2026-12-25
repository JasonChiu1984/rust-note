# 第四版驗收紀錄

在 Linux x86_64 使用 Python 3.12.14、Go 1.24.6、Rust 1.90.0 和 Cargo 鎖檔。兩輪分數與複評後更動詳見[完整報告](../ExpertReview20.html)。檔案內的 Review.md 系列屬過去版本。

## 在解壓縮後重現

| 工作目錄 | 指令或操作 | 結果 | 紀錄 |
|---|---|---|---|
| harbor/atlas | `cargo fmt --check`、`cargo clippy --locked --all-targets -- -D warnings`、`go vet ./...` | 原始三語範例的格式與靜態檢查通過 | [指南](../atlas/README.md) |
| harbor/atlas | `python3 verify.py` | 51 組各三語，153 份程式全通過 | [逐題](../atlas/Results.txt) |
| harbor/atlas | `python3 variants.py` | 75 個情境各三語，225 次判讀全通過 | [逐情境](../atlas/VariantResults.txt) |
| harbor | `sh verify.sh` | 格式、Clippy、1 項單元測試、32 項整合測試、14 個基礎範例通過 | [建置與測試](Harbor.txt) |
| harbor | `python3 migration/verify.py` | 解析 28、回滾 169、佇列 75，每語言 272 列，合計 816 列，另測空輸入 | [移植驗收](Migration.txt) |
| harbor | 依 README 開啟全新暫存資料庫，執行 `python3 tests/demo_check.py`，再用 audit、snapshot 4 與 committed 3 | HTTP 示範與對帳成功，從第 3 筆查完整提交時回到第 2 筆 | [本機執行結果](HTTP.txt) |
| 兩冊 HTML | 在 Chromium 比對來源檔、圖數、行數、搜尋、切換語言及窄螢幕 | 153 份三語程式、45 份主冊檔案和畫面中的程式碼逐字吻合 | [瀏覽器紀錄](Browser.txt) |

三語實驗室 1,286 行含空白行，每行對應一個解說。每份三語程式有架構圖、流程圖及常見錯誤。主冊另有 45 組雙圖和 2 張總覽圖。線上查閱器可能限制 JavaScript 或相對路徑，請使用本機瀏覽器開啟整包內的 HTML。

第 50、51 組變更情境故意讓測試失敗，驗收會比對失敗的測試名稱與非零結束碼。第 50 組還要求實際值為 7、預期值為 8。第 51 組還須確認零值測試成功。每題變更都從原始版本另製副本，無須改寫正式檔案。第 13、18、23、41 組包含分語言預期值。

## 結果的適用範圍

- 初評和複評各 20 名不同的 AI 評閱代理，按領域分工。六項原始分數、證據、建議及處理結果可在 [CSV](../ExpertScores.csv) 核對。按領域等權平均。報告中的兩輪意見對應當時快照，後續改動列於複評後處理。
- 案例覆蓋指定輸入與錯誤路徑。測試未窮舉所有平台、任務交錯或故障。第 44 組印出 closed 無法單憑文字證明作業系統關檔成功。服務未實作公開部署用的存取控制。請使用虛構資料。
- 原始檔和 HTML 嵌入碼是交付時的兩份副本。自行修改檔案後，瀏覽器內容不會跟著重新產生。
