# Harbor 第五版實作筆記複驗方法

本次以 Harbor-Rust-v5.zip 為評分基準。原始封裝與工作區的 276 份檔案逐一比對後，另解壓至獨立目錄執行。使用本機工具快取與鎖定版依賴，沒有模擬首次下載。環境見 [versions.txt](versions.txt)。成績由 20 位分工的 AI 評閱代理給出，未委請外部認證機構。每個專項都附評閱者當次執行的實測摘要，個別實測不累加到 10,440 次的共同驗收計數。

## 核對正式專案與移植教材

|位置|命令|本輪紀錄|
|---|---|---|
|harbor| `sh verify.sh` |[格式、Clippy、33 項測試、14 個範例](project.log)|
|harbor| `python3 migration/verify.py` |[三種語言各 272 列與空佇列](migration.txt)|
|harbor/atlas| `python3 verify.py` |[51 組語法實驗，153 份程式](atlas.txt)|
|harbor/modules|依 README 第 5 步執行|[格式、Clippy、Go vet、模組完整性](static.txt)|
|harbor/modules| `python3 verify.py` |[66 個輸入，198 次執行](basic.txt)|
|harbor/modules| `python3 extended.py` |[3,480 個輸入，10,440 次執行](expanded.txt)|

兩套 modules 驗收的實際紀錄均與原封裝的預期報表逐位元組相同。擴充驗收包含基本測試，核對程序退出狀態、標準輸出內容與結尾換行。產生器涵蓋指定輸入及邊界，未窮舉所有長度的字串或執行緒排程。51 組實驗及早期移植範例是額外回歸測試，評分範圍仍是模組手冊。

## 另行驗證

1. **HTTP 競爭與回放。** 在暫存目錄指定新的 HARBOR_DB，執行 harbor，僅監聽本機。按主冊第 45 節跑一次 tests/demo_check.py。確認後重送原單回 200，只改期限回 409。另送新單預約 A 七件和 B 五件，B 缺貨，訂單查詢回 404、A 仍有七件、流水仍六筆。再用兩個不同單號同時預約 A 七件，一次成功、另一次回 409。A 三欄為 0、7、3，流水增至七筆。以 SIGINT 停止服務，重新用 CLI 分別查 snapshot 5 及 committed 5，預約總數為 1 和 4，後者 through 為 4。見 [http.txt](http.txt)。
2. **升級與集合差。** 在另一個拋棄式 v1 庫建立唯一舊收貨且序號為 7，升級後分別查 0 至 7。再依第 12 組複製訂單明細，比對同數量與不同數量。實測相同明細會被 EXCEPT 去重，按單號及品號分組才發現重複。正常輸入由 Hold::check 拒絕重複 SKU。這是直接改壞儲存資料時的限制。見 [adversarial.txt](adversarial.txt)。
3. **驗收器自身。** 以暫存檔對每一組分別移除測資、替換為重複列、用三字元字串充當陣列、給錯欄數、混入非文字值、空白、換行與 NUL，要求兩支工具共用的 load_cases 全數拒絕。見 [mutations.txt](mutations.txt)。
4. **三語輸入邊界。** 逐一傳入 5、00005、00262、65535，另傳 4,300 個 ASCII 零接 5。最後一例在預設 CPython 3.12 超過十進位字串轉換上限，Go 與 Rust 仍回 503 busy。這個反例超出原有的自動測資。見 [numbers.txt](numbers.txt)。
5. **離線教材。** Chromium 禁用網路後載入完整 HTML 內容，以預選行號、拒絕剪貼簿等條件核對操作。比對 48 個檔案的 1,933 行、96 張圖、66 組案例按鈕、198 條命令參數與 375 像素寬的 84 個分頁。另以檔案解析檢查相對連結及 HTML 錨點。瀏覽器使用 set_content 載入，未直接以 file:// 逐頁點擊。見 [web.txt](web.txt)。

6. **停用 cgo。** 只對單次建置指定 CGO_ENABLED=0，將編譯結果放入暫存目錄。m06 啟動後到首次 Exec 才因替代驅動回錯，m09 則無法解析 sqlite3.ErrNo 等名稱，見 [cgo.txt](cgo.txt)。正常驗收使用 CGO_ENABLED=1。
7. **重複鍵。** 在原清單起首插入與既有模組同名的空陣列，另把名稱中的 m 寫作 JSON 跳脫序列。原版兩次都被後方有效鍵覆寫，修訂本會先拒絕兩種重複。見 [duplicates.txt](duplicates.txt)。修訂本另有[基本比對](final-basic.txt)、[擴充驗收](final-expanded.txt)與[離線檢查](final-web.txt)。

資料庫、連接埠與編譯快取均為驗證用途。不得以正式環境資料庫執行故障注入測試。
