# 第五版驗證紀錄

[模組實作手冊](Modules.html)　·　[執行步驟與版本](README.md)　·　[校閱明細](Review20.html)

## 程式與資料一致性

|範圍|觀察與判準|
|---|---|
|正式專案|在 harbor 執行 `sh verify.sh`。格式、Clippy、1 項單元測試、32 項 Linux 整合測試與 14 個教學範例執行成功。|
|對照實驗|Rust 格式與 Clippy、Go 格式、vet 和模組查驗通過。以 [66 個基本案例](Results.txt) 比較三個獨立程序的退出狀態與逐位元組輸出，198 次符合。|
|邊界|[3,480 個輸入](ExtendedResults.txt) 內含上述 66 個案例，10,440 次符合。各組的預期值與輸入生成方式見 [extended.py](extended.py)。超出指定輸入域的行為未作保證。|
|驗收工具|每組額外測八種失敗情形，涵蓋漏列、重複、以字串代替陣列、欄數錯誤、非字串、空白、換行與 NUL。96 份有缺陷的清單均被兩套驗收共用的 load_cases 拒絕。|
|原文|48 份逐行頁組回的程式逐字等於原檔。883 行正式程式與 1,050 行實驗合計 1,933 行，含 85 行空白分隔。另核對 96 張內嵌 SVG、66 個測資按鈕與全部頁內連結。|
|瀏覽器|Chromium 禁用網路後載入 HTML 內容，測試預選行號、搜尋、命令更新、答案展開、剪貼簿不可用時選取整份程式。375 像素寬共 84 個分頁無整頁橫向溢出。寬圖及表格可在區塊內捲動。本環境的瀏覽器政策禁止直接載入 file://，本次用 set_content 載入相同內容，另以檔案檢查相對路徑。|

## 三個可重現的反例

### 1　截到序號 5

在全新示範庫按[主冊第 45 節](../Rust.html#c45)執行一次 tests/demo_check.py。這個工具自己呼叫 demo.sh。核對通過後停止服務，讓兩個終端機使用相同的 HARBOR_DB，再從 harbor 目錄執行下列命令。實測三欄依序為可用、預約、售出。

|命令|A|B|解讀|
|---|---|---|---|
|`cargo run --locked -- snapshot 5`|7、0、3|4、1、0|逐筆截斷，只含 A 的確認。|
|`cargo run --locked -- committed 5`|7、3、0|4、1、0|完整尾端為 4，A 和 B 都仍在預約。|
|`cargo run --locked -- audit`|7、0、3|4、0、1|命令只印出 ledger balanced。兩欄是依完整六筆流水算出的目前帳面。|

### 2　只有一筆舊收貨，序號卻是 7

依 [m11 的三語實驗](Modules.html#m11-compare)輸入 7。另在暫存檔用 schema.sql 建 v1，按 m11 的資料準備方法寫 A 十件和對應的單一憑證與流水，明定 seq 為 7。讓 HARBOR_DB 指向此檔，執行 `cargo run --locked -- upgrade`，再分別用 `cargo run --locked -- committed 0` 到 `committed 7` 查詢。實測 0 為空，1 至 6 均退出失敗並顯示 unknown pre-upgrade transaction boundary，7 則有 A 十件。

### 3　重複明細逃過集合比對

僅在可丟棄副本操作。收 A 十件，訂單 o 預約 A 兩件，保留一筆 held 流水與 8、2、0 的帳面。將既有訂單 JSON 的 lines 中相同品號與數量複製一份。實測 audit.sql 仍回空，使用 [m12 除錯](Modules.html#m12-errors)的分組檢查可查到 o、A、2。將第二份的數量改為 3 後，audit.sql 才回 A。正常業務輸入由 Hold::check 先擋下重複品號。本版保留正式查詢的原有行為，這個限制適用於直接改壞的資料。
