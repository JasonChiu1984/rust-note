# 互動教室逐題實測紀錄

[開啟教室](https://jasonchiu1984.github.io/rust-note/) · [789 筆編輯器紀錄](executions.jsonl) · [225 筆變更題紀錄](variants.jsonl) · [上一輪 Binder 驗收](ONLINE.md)

本輪以 GitHub Pages 正式網址為起點，從 [7f947c4](https://github.com/JasonChiu1984/rust-note/tree/7f947c4) 開始，分批修正並重測至 [8eed53a](https://github.com/JasonChiu1984/rust-note/tree/8eed53a)。**263 個入口各做原版、修改、故意出錯三次檢查，全數通過。** 另依教材列出的 75 種修改，各跑 Python、Go、Rust 三版，225 項均符合各自的預期。測試使用教材提供的資料。工業通訊使用教室內的模擬站，未連接工廠設備。

| 執行環境 | 範例數 | 三輪檢查 |
|---|---:|---:|
| 瀏覽器 Pyodide | 71 | 213 |
| Go Playground | 65 | 195 |
| Rust Playground，含 SQL 整合測試 | 101 | 303 |
| Binder 完整專案 | 26 | 78 |
| 合計 | 263 | 789 |

## 如何讀分數

20 個校閱代理分組檢查同一套 Chromium 實跑紀錄，各自另在正式站修改程式補測。評分依原版行為、修改前後差異、中文診斷與行號、教材對照逐題判定。每題等權，初評平均 **99.62**，17 題低於 99 分。修正後最低 **100**，平均 **100.00**。表中未扣分的項目保留原評。這些分數是分組內部校閱結果，沒有第三方認證。執行環境可用性仍受公共服務、網路和冷啟動時間影響。

- **原版**從該課按鈕開啟編輯器。三語輸出依預期檔核對，模組使用教材第一個參數，整合測試核對通過數。表中的 ↵ 代表行與行之間的換行。
- **修改版**在編輯器全選並輸入新程式，核對暫存內容後實跑。一般程式加印題號標記，確認可觀察到新內容且原輸出不變。Go 的標記由 init 寫到標準錯誤。Rust 測試另加一個斷言案例，SQL 新增暫存表或明定升序，TOML 變更套件說明或元件順序。教材指定的實質變更另由[變更題清單](../../interactive/harbor/atlas/variants.json)驗證。
- **錯誤版**從原碼加入未定義名稱、錯誤型別、拼錯的 SQL、缺少右括號的 TOML 或沒有條件的 Shell 分支。程式必須失敗、原始錯誤與中文提示一致，點行號後須選中實際改錯的整行。第 50、51 組的變更題還會刻意令斷言失敗。
- **重測**保留各案例最後一次核對的結果。各階段分別在初版、[錯誤定位修訂](https://github.com/JasonChiu1984/rust-note/tree/6f15ac7)、[讀檔練習修訂](https://github.com/JasonChiu1984/rust-note/tree/6ee31f2) 和[換行修訂](https://github.com/JasonChiu1984/rust-note/tree/8eed53a) 執行。每次修正後重跑受影響項目。主表不重複計入重試、校閱代理補測與相同程式的重播。兩份 JSONL 檔按行記錄輸出、標準錯誤、診斷、跳轉內容和時間。程式出錯的紀錄中，狀態「執行失敗」是預期結果。

## 代表性修正

| 課程 | 如何重現與核對 |
|---|---|
| [歷史快照](https://jasonchiu1984.github.io/rust-note/#c22/read) | 原本的六項測試沒有呼叫快照。改用九項完整性測試後，把快照上限往前移一筆會有三項失敗。模組 07 同步修正。 |
| [SQL 稽核](https://jasonchiu1984.github.io/rust-note/#c43/read) | 將 SUM(l.da) 改為 SUM(l.inbound)。提示應指出查無欄位，按行號應選中第 18 行。定位會計入中文註解的 UTF-8 位元組長度。 |
| [空白清理](https://jasonchiu1984.github.io/rust-note/#s18/rs) | 全部改成空格，輸出仍含一個換行。第 25 組全部排除時也相同。原先瀏覽器解析 pre 會捨棄第一個換行，現改為純文字寫入。 |
| [字典與零值](https://jasonchiu1984.github.io/rust-note/#s30/py) | 改成直接索引 stock[key]。先印出 0，第二次找不到 B，提示如何以 in 或 get 判斷缺鍵。第 39 組也補清楚未知報價與零元的差異。 |
| [讀檔](https://jasonchiu1984.github.io/rust-note/#s45/py) | 第 44 組改開 go.mod 仍會印出 closed。第 45 組改讀 other.txt 會印出 A區和單一換行。網頁三語版都已附檔。 |
| [佇列](https://jasonchiu1984.github.io/rust-note/#s47/py) | 分別說明 CPython 腳本與線上教室是否允許頂層 await，並指出滿載時的等待條件。 |
| [設定與診斷](https://jasonchiu1984.github.io/rust-note/#c31/read) | 移除工具鏈表頭右括號，錯誤指向第 1 行。另補上 Shell 條件、Go 與 Python 變數名稱、Rust 型別以及 const 初始化限制。 |

## 重現方式

從儲存庫根目錄執行，需 Python 和 Playwright 套件。只讀驗收紀錄不會呼叫線上編譯器。若要操作正式站，需另備 Chromium。下方只重跑一題及一組變更，完整批次會使用公共服務，遇到限流應暫停。

```sh
python3 learn/studio/verify_audit.py learn/studio/executions.jsonl --variants learn/studio/variants.jsonl
python3 learn/studio/audit.py rs /tmp/harbor-rust.jsonl s18rs
python3 learn/studio/verify_audit.py --partial /tmp/harbor-rust.jsonl
python3 learn/studio/check_variants.py rs /tmp/harbor-variants.jsonl 18
```

完整程式見 [編輯器實跑](audit.py)、[比對條件](verify_audit.py)、[變更題實跑](check_variants.py)。以下連結開啟該課。模組選對應語言，通訊範例的 net 入口請按「連線實作」。


### 第 01 組 · 13 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [c32](https://jasonchiu1984.github.io/rust-note/#c32/read) | OK A 3 ↵ ERR qty ↵ ERR sku | 增加列印 | NameError | 1 | 100 | 100 |
| [c35](https://jasonchiu1984.github.io/rust-note/#c35/read) | OK 7 4 ↵ NO 10 5 | 增加列印 | NameError | 1 | 100 | 100 |
| [c38](https://jasonchiu1984.github.io/rust-note/#c38/read) | OK 7 ↵ NO 7 ↵ OK 3 ↵ OK 0 ↵ NO 0 ↵ NO 0 | 增加列印 | NameError | 1 | 100 | 100 |
| [s01py](https://jasonchiu1984.github.io/rust-note/#s01/py) | 3 | 增加列印 | NameError | 1 | 100 | 100 |
| [s02py](https://jasonchiu1984.github.io/rust-note/#s02/py) | 5 | 增加列印 | NameError | 1 | 100 | 100 |
| [s03py](https://jasonchiu1984.github.io/rust-note/#s03/py) | 3000000000 | 增加列印 | NameError | 1 | 100 | 100 |
| [s04py](https://jasonchiu1984.github.io/rust-note/#s04/py) | 10 | 增加列印 | NameError | 1 | 100 | 100 |
| [s05py](https://jasonchiu1984.github.io/rust-note/#s05/py) | 5 2 | 增加列印 | NameError | 1 | 100 | 100 |
| [s06py](https://jasonchiu1984.github.io/rust-note/#s06/py) | allow | 增加列印 | NameError | 1 | 100 | 100 |
| [s07py](https://jasonchiu1984.github.io/rust-note/#s07/py) | 80 | 增加列印 | NameError | 1 | 100 | 100 |
| [s08py](https://jasonchiu1984.github.io/rust-note/#s08/py) | 3 | 增加列印 | NameError | 1 | 100 | 100 |
| [s09py](https://jasonchiu1984.github.io/rust-note/#s09/py) | 6 | 增加列印 | NameError | 1 | 100 | 100 |
| [s10py](https://jasonchiu1984.github.io/rust-note/#s10/py) | 0 | 增加列印 | NameError | 1 | 100 | 100 |

### 第 02 組 · 14 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [s11py](https://jasonchiu1984.github.io/rust-note/#s11/py) | 3 | 增加列印 | NameError | 1 | 100 | 100 |
| [s12py](https://jasonchiu1984.github.io/rust-note/#s12/py) | n=7 | 增加列印 | NameError | 1 | 100 | 100 |
| [s13py](https://jasonchiu1984.github.io/rust-note/#s13/py) | 42 | 增加列印 | NameError | 1 | 100 | 100 |
| [s14py](https://jasonchiu1984.github.io/rust-note/#s14/py) | SKU-42 | 增加列印 | NameError | 1 | 100 | 100 |
| [s15py](https://jasonchiu1984.github.io/rust-note/#s15/py) | 6 | 增加列印 | NameError | 1 | 100 | 100 |
| [s16py](https://jasonchiu1984.github.io/rust-note/#s16/py) | 2 | 增加列印 | NameError | 1 | 100 | 100 |
| [s17py](https://jasonchiu1984.github.io/rust-note/#s17/py) | 3 | 增加列印 | NameError | 1 | 100 | 100 |
| [s18py](https://jasonchiu1984.github.io/rust-note/#s18/py) | A B | 增加列印 | NameError | 1 | 100 | 100 |
| [s19py](https://jasonchiu1984.github.io/rust-note/#s19/py) | 1 | 增加列印 | NameError | 1 | 100 | 100 |
| [s20py](https://jasonchiu1984.github.io/rust-note/#s20/py) | 2 | 增加列印 | NameError | 1 | 100 | 100 |
| [s21py](https://jasonchiu1984.github.io/rust-note/#s21/py) | 3 | 增加列印 | NameError | 1 | 100 | 100 |
| [s22py](https://jasonchiu1984.github.io/rust-note/#s22/py) | 7 | 增加列印 | NameError | 1 | 100 | 100 |
| [s23py](https://jasonchiu1984.github.io/rust-note/#s23/py) | 7 | 增加列印 | NameError | 1 | 100 | 100 |
| [s24py](https://jasonchiu1984.github.io/rust-note/#s24/py) | 0:A ↵ 1:B | 增加列印 | NameError | 1 | 100 | 100 |

### 第 03 組 · 14 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [s25py](https://jasonchiu1984.github.io/rust-note/#s25/py) | 2 5 | 增加列印 | NameError | 1 | 100 | 100 |
| [s26py](https://jasonchiu1984.github.io/rust-note/#s26/py) | 1 2 3 | 增加列印 | NameError | 1 | 100 | 100 |
| [s27py](https://jasonchiu1984.github.io/rust-note/#s27/py) | 10 | 增加列印 | NameError | 1 | 100 | 100 |
| [s28py](https://jasonchiu1984.github.io/rust-note/#s28/py) | 2 7 | 增加列印 | NameError | 1 | 100 | 100 |
| [s29py](https://jasonchiu1984.github.io/rust-note/#s29/py) | 1 | 增加列印 | NameError | 1 | 100 | 100 |
| [s30py](https://jasonchiu1984.github.io/rust-note/#s30/py) | 0 ↵ missing | 增加列印 | NameError | 1 | 94 | 100 |
| [s31py](https://jasonchiu1984.github.io/rust-note/#s31/py) | 2 | 增加列印 | NameError | 1 | 100 | 100 |
| [s32py](https://jasonchiu1984.github.io/rust-note/#s32/py) | 2 | 增加列印 | NameError | 1 | 100 | 100 |
| [s33py](https://jasonchiu1984.github.io/rust-note/#s33/py) | 7 | 增加列印 | NameError | 1 | 100 | 100 |
| [s34py](https://jasonchiu1984.github.io/rust-note/#s34/py) | 8 | 增加列印 | NameError | 1 | 100 | 100 |
| [s35py](https://jasonchiu1984.github.io/rust-note/#s35/py) | A=3 | 增加列印 | NameError | 1 | 100 | 100 |
| [s36py](https://jasonchiu1984.github.io/rust-note/#s36/py) | 6 | 增加列印 | NameError | 1 | 100 | 100 |
| [s37py](https://jasonchiu1984.github.io/rust-note/#s37/py) | 5 | 增加列印 | NameError | 1 | 100 | 100 |
| [s38py](https://jasonchiu1984.github.io/rust-note/#s38/py) | 7 A | 增加列印 | NameError | 1 | 100 | 100 |

### 第 04 組 · 14 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [s39py](https://jasonchiu1984.github.io/rust-note/#s39/py) | 0 ↵ none | 增加列印 | NameError | 1 | 100 | 100 |
| [s40py](https://jasonchiu1984.github.io/rust-note/#s40/py) | 3 ↵ invalid ↵ 2 | 增加列印 | NameError | 1 | 100 | 100 |
| [s41py](https://jasonchiu1984.github.io/rust-note/#s41/py) | 8 ↵ invalid | 增加列印 | NameError | 1 | 100 | 100 |
| [s42py](https://jasonchiu1984.github.io/rust-note/#s42/py) | count text | 增加列印 | NameError | 1 | 100 | 100 |
| [s43py](https://jasonchiu1984.github.io/rust-note/#s43/py) | order.txt | 增加列印 | NameError | 1 | 100 | 100 |
| [s44py](https://jasonchiu1984.github.io/rust-note/#s44/py) | closed | 增加列印 | NameError | 1 | 94 | 100 |
| [s45py](https://jasonchiu1984.github.io/rust-note/#s45/py) | 北區 | 增加列印 | NameError | 1 | 96 | 100 |
| [s46py](https://jasonchiu1984.github.io/rust-note/#s46/py) | 42 | 增加列印 | NameError | 1 | 100 | 100 |
| [s47py](https://jasonchiu1984.github.io/rust-note/#s47/py) | full | 增加列印 | NameError | 1 | 98 | 100 |
| [s48py](https://jasonchiu1984.github.io/rust-note/#s48/py) | 7 | 增加列印 | NameError | 1 | 100 | 100 |
| [s49py](https://jasonchiu1984.github.io/rust-note/#s49/py) | 0 ↵ closed | 增加列印 | NameError | 1 | 100 | 100 |
| [s50py](https://jasonchiu1984.github.io/rust-note/#s50/py) | 1 項測試 | 增加列印 | NameError | 1 | 100 | 100 |
| [s51py](https://jasonchiu1984.github.io/rust-note/#s51/py) | 2 項測試 | 增加列印 | NameError | 1 | 100 | 100 |
| [m01py](https://jasonchiu1984.github.io/rust-note/#m01/py) | 0 0 | 增加列印 | NameError | 1 | 100 | 100 |

### 第 05 組 · 16 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [m02py](https://jasonchiu1984.github.io/rust-note/#m02/py) | Confirmed | 增加列印 | NameError | 1 | 100 | 100 |
| [m03py](https://jasonchiu1984.github.io/rust-note/#m03/py) | reject | 增加列印 | NameError | 1 | 100 | 100 |
| [m04py](https://jasonchiu1984.github.io/rust-note/#m04/py) | 1 1 | 增加列印 | NameError | 1 | 100 | 100 |
| [m05py](https://jasonchiu1984.github.io/rust-note/#m05/py) | ok 2 2 | 增加列印 | NameError | 1 | 100 | 100 |
| [m06py](https://jasonchiu1984.github.io/rust-note/#m06/py) | held 2 3 | 增加列印 | NameError | 1 | 100 | 100 |
| [m07py](https://jasonchiu1984.github.io/rust-note/#m07/py) | 0 0 0 | 增加列印 | NameError | 1 | 100 | 100 |
| [m08py](https://jasonchiu1984.github.io/rust-note/#m08/py) | AR | 增加列印 | NameError | 1 | 100 | 100 |
| [m09py](https://jasonchiu1984.github.io/rust-note/#m09/py) | 503 busy | 增加列印 | NameError | 1 | 100 | 100 |
| [m10py](https://jasonchiu1984.github.io/rust-note/#m10/py) | snapshot 3 | 增加列印 | NameError | 1 | 100 | 100 |
| [m11py](https://jasonchiu1984.github.io/rust-note/#m11/py) | 0 | 增加列印 | NameError | 1 | 100 | 100 |
| [m12py](https://jasonchiu1984.github.io/rust-note/#m12/py) | A | 增加列印 | NameError | 1 | 100 | 100 |
| [l01py](https://jasonchiu1984.github.io/rust-note/#field/l01) | /articles/stock ↵ /articles/rust | 增加列印 | NameError | 1 | 100 | 100 |
| [l02py](https://jasonchiu1984.github.io/rust-note/#field/l02) | 2025-01-06  Δ 1.96%  MA3 102.00 | 增加列印 | NameError | 1 | 100 | 100 |
| [l03py](https://jasonchiu1984.github.io/rust-note/#field/l03) | 3 h  21.2–23.1 °C  1.7 mm | 增加列印 | NameError | 1 | 100 | 100 |
| [l04py](https://jasonchiu1984.github.io/rust-note/#field/l04) | 25.3 °C | 增加列印 | NameError | 1 | 100 | 100 |
| [l05py](https://jasonchiu1984.github.io/rust-note/#field/l05) | RX 65536  TX 65536  MaxMessage 0  MaxChunk 0 | 增加列印 | NameError | 1 | 100 | 100 |

### 第 06 組 · 13 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [c33](https://jasonchiu1984.github.io/rust-note/#c33/read) | OK A 3 ↵ ERR qty ↵ ERR sku | 增加列印 | undefined: missingAuditInput | 53 | 100 | 100 |
| [c36](https://jasonchiu1984.github.io/rust-note/#c36/read) | OK 7 4 ↵ NO 10 5 | 增加列印 | undefined: missingAuditInput | 41 | 100 | 100 |
| [c39](https://jasonchiu1984.github.io/rust-note/#c39/read) | OK 7 ↵ NO 7 ↵ OK 3 ↵ OK 0 ↵ NO 0 ↵ NO 0 | 增加列印 | undefined: missingAuditInput | 42 | 100 | 100 |
| [s01go](https://jasonchiu1984.github.io/rust-note/#s01/go) | 3 | 增加列印 | undefined: missingAuditInput | 10 | 100 | 100 |
| [s02go](https://jasonchiu1984.github.io/rust-note/#s02/go) | 5 | 增加列印 | undefined: missingAuditInput | 11 | 100 | 100 |
| [s03go](https://jasonchiu1984.github.io/rust-note/#s03/go) | 3000000000 | 增加列印 | undefined: missingAuditInput | 10 | 100 | 100 |
| [s04go](https://jasonchiu1984.github.io/rust-note/#s04/go) | 10 | 增加列印 | undefined: missingAuditInput | 11 | 100 | 100 |
| [s05go](https://jasonchiu1984.github.io/rust-note/#s05/go) | 5 2 | 增加列印 | undefined: missingAuditInput | 11 | 100 | 100 |
| [s06go](https://jasonchiu1984.github.io/rust-note/#s06/go) | allow | 增加列印 | undefined: missingAuditInput | 14 | 100 | 100 |
| [s07go](https://jasonchiu1984.github.io/rust-note/#s07/go) | 80 | 增加列印 | undefined: missingAuditInput | 14 | 100 | 100 |
| [s08go](https://jasonchiu1984.github.io/rust-note/#s08/go) | 3 | 增加列印 | undefined: missingAuditInput | 13 | 100 | 100 |
| [s09go](https://jasonchiu1984.github.io/rust-note/#s09/go) | 6 | 增加列印 | undefined: missingAuditInput | 13 | 100 | 100 |
| [s10go](https://jasonchiu1984.github.io/rust-note/#s10/go) | 0 | 增加列印 | undefined: missingAuditInput | 13 | 100 | 100 |

### 第 07 組 · 13 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [s11go](https://jasonchiu1984.github.io/rust-note/#s11/go) | 3 | 增加列印 | undefined: missingAuditInput | 16 | 100 | 100 |
| [s12go](https://jasonchiu1984.github.io/rust-note/#s12/go) | n=7 | 增加列印 | undefined: missingAuditInput | 10 | 100 | 100 |
| [s13go](https://jasonchiu1984.github.io/rust-note/#s13/go) | 42 | 增加列印 | undefined: missingAuditInput | 16 | 100 | 100 |
| [s14go](https://jasonchiu1984.github.io/rust-note/#s14/go) | SKU-42 | 增加列印 | undefined: missingAuditInput | 12 | 100 | 100 |
| [s15go](https://jasonchiu1984.github.io/rust-note/#s15/go) | 6 | 增加列印 | undefined: missingAuditInput | 10 | 100 | 100 |
| [s16go](https://jasonchiu1984.github.io/rust-note/#s16/go) | 2 | 增加列印 | undefined: missingAuditInput | 11 | 100 | 100 |
| [s17go](https://jasonchiu1984.github.io/rust-note/#s17/go) | 3 | 增加列印 | undefined: missingAuditInput | 12 | 100 | 100 |
| [s18go](https://jasonchiu1984.github.io/rust-note/#s18/go) | A B | 增加列印 | undefined: missingAuditInput | 12 | 100 | 100 |
| [s19go](https://jasonchiu1984.github.io/rust-note/#s19/go) | 1 | 增加列印 | undefined: missingAuditInput | 15 | 100 | 100 |
| [s20go](https://jasonchiu1984.github.io/rust-note/#s20/go) | 2 | 增加列印 | undefined: missingAuditInput | 10 | 100 | 100 |
| [s21go](https://jasonchiu1984.github.io/rust-note/#s21/go) | 3 | 增加列印 | undefined: missingAuditInput | 11 | 100 | 100 |
| [s22go](https://jasonchiu1984.github.io/rust-note/#s22/go) | 7 | 增加列印 | undefined: missingAuditInput | 14 | 100 | 100 |
| [s23go](https://jasonchiu1984.github.io/rust-note/#s23/go) | 7 | 增加列印 | undefined: missingAuditInput | 11 | 100 | 100 |

### 第 08 組 · 13 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [s24go](https://jasonchiu1984.github.io/rust-note/#s24/go) | 0:A ↵ 1:B | 增加列印 | undefined: missingAuditInput | 12 | 100 | 100 |
| [s25go](https://jasonchiu1984.github.io/rust-note/#s25/go) | 2 5 | 增加列印 | undefined: missingAuditInput | 18 | 100 | 100 |
| [s26go](https://jasonchiu1984.github.io/rust-note/#s26/go) | 1 2 3 | 增加列印 | undefined: missingAuditInput | 12 | 100 | 100 |
| [s27go](https://jasonchiu1984.github.io/rust-note/#s27/go) | 10 | 增加列印 | undefined: missingAuditInput | 14 | 100 | 100 |
| [s28go](https://jasonchiu1984.github.io/rust-note/#s28/go) | 2 7 | 增加列印 | undefined: missingAuditInput | 13 | 100 | 100 |
| [s29go](https://jasonchiu1984.github.io/rust-note/#s29/go) | 1 | 增加列印 | undefined: missingAuditInput | 15 | 100 | 100 |
| [s30go](https://jasonchiu1984.github.io/rust-note/#s30/go) | 0 ↵ missing | 增加列印 | undefined: missingAuditInput | 16 | 100 | 100 |
| [s31go](https://jasonchiu1984.github.io/rust-note/#s31/go) | 2 | 增加列印 | undefined: missingAuditInput | 13 | 100 | 100 |
| [s32go](https://jasonchiu1984.github.io/rust-note/#s32/go) | 2 | 增加列印 | undefined: missingAuditInput | 13 | 100 | 100 |
| [s33go](https://jasonchiu1984.github.io/rust-note/#s33/go) | 7 | 增加列印 | undefined: missingAuditInput | 13 | 100 | 100 |
| [s34go](https://jasonchiu1984.github.io/rust-note/#s34/go) | 8 | 增加列印 | undefined: missingAuditInput | 12 | 100 | 100 |
| [s35go](https://jasonchiu1984.github.io/rust-note/#s35/go) | A=3 | 增加列印 | undefined: missingAuditInput | 15 | 100 | 100 |
| [s36go](https://jasonchiu1984.github.io/rust-note/#s36/go) | 6 | 增加列印 | undefined: missingAuditInput | 18 | 100 | 100 |

### 第 09 組 · 13 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [s37go](https://jasonchiu1984.github.io/rust-note/#s37/go) | 5 | 增加列印 | undefined: missingAuditInput | 19 | 100 | 100 |
| [s38go](https://jasonchiu1984.github.io/rust-note/#s38/go) | 7 A | 增加列印 | undefined: missingAuditInput | 13 | 100 | 100 |
| [s39go](https://jasonchiu1984.github.io/rust-note/#s39/go) | 0 ↵ none | 增加列印 | undefined: missingAuditInput | 19 | 99 | 100 |
| [s40go](https://jasonchiu1984.github.io/rust-note/#s40/go) | 3 ↵ invalid ↵ 2 | 增加列印 | undefined: missingAuditInput | 24 | 100 | 100 |
| [s41go](https://jasonchiu1984.github.io/rust-note/#s41/go) | 8 ↵ invalid | 增加列印 | undefined: missingAuditInput | 25 | 100 | 100 |
| [s42go](https://jasonchiu1984.github.io/rust-note/#s42/go) | count text | 增加列印 | undefined: missingAuditInput | 20 | 100 | 100 |
| [s43go](https://jasonchiu1984.github.io/rust-note/#s43/go) | order.txt | 增加列印 | undefined: missingAuditInput | 11 | 100 | 100 |
| [s44go](https://jasonchiu1984.github.io/rust-note/#s44/go) | closed | 增加列印 | undefined: missingAuditInput | 19 | 100 | 100 |
| [s45go](https://jasonchiu1984.github.io/rust-note/#s45/go) | 北區 | 增加列印 | undefined: missingAuditInput | 18 | 100 | 100 |
| [s46go](https://jasonchiu1984.github.io/rust-note/#s46/go) | 42 | 增加列印 | undefined: missingAuditInput | 15 | 100 | 100 |
| [s47go](https://jasonchiu1984.github.io/rust-note/#s47/go) | full | 增加列印 | undefined: missingAuditInput | 17 | 100 | 100 |
| [s48go](https://jasonchiu1984.github.io/rust-note/#s48/go) | 7 | 增加列印 | undefined: missingAuditInput | 12 | 100 | 100 |
| [s49go](https://jasonchiu1984.github.io/rust-note/#s49/go) | 0 ↵ closed | 增加列印 | undefined: missingAuditInput | 19 | 100 | 100 |

### 第 10 組 · 13 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [s50go](https://jasonchiu1984.github.io/rust-note/#s50/go) | 1 項測試 | 增加列印 | undefined: missingAuditInput | 13 | 100 | 100 |
| [s51go](https://jasonchiu1984.github.io/rust-note/#s51/go) | 2 項測試 | 增加列印 | undefined: missingAuditInput | 21 | 100 | 100 |
| [m01go](https://jasonchiu1984.github.io/rust-note/#m01/go) | 0 0 | 增加列印 | undefined: missingAuditInput | 23 | 100 | 100 |
| [m02go](https://jasonchiu1984.github.io/rust-note/#m02/go) | Confirmed | 增加列印 | undefined: missingAuditInput | 33 | 100 | 100 |
| [m05go](https://jasonchiu1984.github.io/rust-note/#m05/go) | ok 2 2 | 增加列印 | undefined: missingAuditInput | 39 | 100 | 100 |
| [m07go](https://jasonchiu1984.github.io/rust-note/#m07/go) | 0 0 0 | 增加列印 | undefined: missingAuditInput | 40 | 100 | 100 |
| [m08go](https://jasonchiu1984.github.io/rust-note/#m08/go) | AR | 增加列印 | undefined: missingAuditInput | 39 | 100 | 100 |
| [m10go](https://jasonchiu1984.github.io/rust-note/#m10/go) | snapshot 3 | 增加列印 | undefined: missingAuditInput | 43 | 100 | 100 |
| [l01go](https://jasonchiu1984.github.io/rust-note/#field/l01) | /articles/stock ↵ /articles/rust | 增加列印 | undefined: missingAuditInput | 45 | 100 | 100 |
| [l02go](https://jasonchiu1984.github.io/rust-note/#field/l02) | 2025-01-06  Δ 1.96%  MA3 102.00 | 增加列印 | undefined: missingAuditInput | 43 | 100 | 100 |
| [l03go](https://jasonchiu1984.github.io/rust-note/#field/l03) | 3 h  21.2–23.1 °C  1.7 mm | 增加列印 | undefined: missingAuditInput | 51 | 100 | 100 |
| [l04go](https://jasonchiu1984.github.io/rust-note/#field/l04) | 25.3 °C | 增加列印 | undefined: missingAuditInput | 33 | 100 | 100 |
| [l05go](https://jasonchiu1984.github.io/rust-note/#field/l05) | RX 65536  TX 65536  MaxMessage 0  MaxChunk 0 | 增加列印 | undefined: missingAuditInput | 31 | 100 | 100 |

### 第 11 組 · 14 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [c1](https://jasonchiu1984.github.io/rust-note/#c1/read) | Some(1000) | 增加列印 | E0308 | 14 | 100 | 100 |
| [c2](https://jasonchiu1984.github.io/rust-note/#c2/read) | TEA-01 × 3 | 增加列印 | E0308 | 15 | 100 | 100 |
| [c3](https://jasonchiu1984.github.io/rust-note/#c3/read) | [4, 4] | 增加列印 | E0308 | 22 | 100 | 100 |
| [c4](https://jasonchiu1984.github.io/rust-note/#c4/read) | 北區 → TEA | 增加列印 | E0308 | 23 | 100 | 100 |
| [c5](https://jasonchiu1984.github.io/rust-note/#c5/read) | Ok(Open(5)) | 增加列印 | E0308 | 25 | 100 | 100 |
| [c6](https://jasonchiu1984.github.io/rust-note/#c6/read) | Ok(8) | 增加列印 | E0308 | 22 | 100 | 100 |
| [c7](https://jasonchiu1984.github.io/rust-note/#c7/read) | [("A", 7)] | 增加列印 | E0308 | 15 | 100 | 100 |
| [c8](https://jasonchiu1984.github.io/rust-note/#c8/read) | [2, 3] | 增加列印 | E0308 | 22 | 100 | 100 |
| [c9](https://jasonchiu1984.github.io/rust-note/#c9/read) | [4, 5] | 增加列印 | E0308 | 16 | 100 | 100 |
| [c10](https://jasonchiu1984.github.io/rust-note/#c10/read) | left=1 sold=4 | 增加列印 | E0308 | 26 | 100 | 100 |
| [c11](https://jasonchiu1984.github.io/rust-note/#c11/read) | total=10 | 增加列印 | E0308 | 17 | 100 | 100 |
| [c12](https://jasonchiu1984.github.io/rust-note/#c12/read) | 3 → true ↵ 4 → false | 增加列印 | E0308 | 25 | 100 | 100 |
| [c13](https://jasonchiu1984.github.io/rust-note/#c13/read) | {"sku":"A","qty":0} | 增加列印 | E0308 | 20 | 100 | 100 |
| [c14](https://jasonchiu1984.github.io/rust-note/#c14/read) | 15 | 增加列印 | E0308 | 17 | 100 | 100 |

### 第 12 組 · 12 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [c17](https://jasonchiu1984.github.io/rust-note/#c17/read) | 6 項測試 | 增至 7 項測試 | E0308 | 137 | 100 | 100 |
| [c18](https://jasonchiu1984.github.io/rust-note/#c18/read) | 6 項測試 | 增設暫存表 | SqlInputError | 1 | 92 | 100 |
| [c19](https://jasonchiu1984.github.io/rust-note/#c19/read) | 6 項測試 | 增至 7 項測試 | E0308 | 132 | 100 | 100 |
| [c20](https://jasonchiu1984.github.io/rust-note/#c20/read) | 6 項測試 | 增至 7 項測試 | E0308 | 107 | 100 | 100 |
| [c21](https://jasonchiu1984.github.io/rust-note/#c21/read) | 6 項測試 | 增至 7 項測試 | E0308 | 126 | 100 | 100 |
| [c22](https://jasonchiu1984.github.io/rust-note/#c22/read) | 9 項測試 | 增至 10 項測試 | E0308 | 82 | 88 | 100 |
| [c34](https://jasonchiu1984.github.io/rust-note/#c34/read) | OK A 3 ↵ ERR qty ↵ ERR sku | 增加列印 | E0308 | 33 | 100 | 100 |
| [c37](https://jasonchiu1984.github.io/rust-note/#c37/read) | OK 7 4 ↵ NO 10 5 | 增加列印 | E0308 | 29 | 100 | 100 |
| [c40](https://jasonchiu1984.github.io/rust-note/#c40/read) | OK 7 ↵ NO 7 ↵ OK 3 ↵ OK 0 ↵ NO 0 ↵ NO 0 | 增加列印 | E0308 | 31 | 100 | 100 |
| [c42](https://jasonchiu1984.github.io/rust-note/#c42/read) | 9 項測試 | 增設暫存表 | SqlInputError | 1 | 92 | 100 |
| [c43](https://jasonchiu1984.github.io/rust-note/#c43/read) | 9 項測試 | 指定 ASC | SqlInputError | 1 | 84 | 100 |
| [c44](https://jasonchiu1984.github.io/rust-note/#c44/read) | 9 項測試 | 增至 10 項測試 | E0308 | 267 | 100 | 100 |

### 第 13 組 · 13 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [s01rs](https://jasonchiu1984.github.io/rust-note/#s01/rs) | 3 | 增加列印 | E0308 | 6 | 100 | 100 |
| [s02rs](https://jasonchiu1984.github.io/rust-note/#s02/rs) | 5 | 增加列印 | E0308 | 7 | 100 | 100 |
| [s03rs](https://jasonchiu1984.github.io/rust-note/#s03/rs) | 3000000000 | 增加列印 | E0308 | 6 | 100 | 100 |
| [s04rs](https://jasonchiu1984.github.io/rust-note/#s04/rs) | 10 | 增加列印 | E0308 | 7 | 100 | 100 |
| [s05rs](https://jasonchiu1984.github.io/rust-note/#s05/rs) | 5 2 | 增加列印 | E0308 | 7 | 100 | 100 |
| [s06rs](https://jasonchiu1984.github.io/rust-note/#s06/rs) | allow | 增加列印 | E0308 | 8 | 100 | 100 |
| [s07rs](https://jasonchiu1984.github.io/rust-note/#s07/rs) | 80 | 增加列印 | E0308 | 7 | 100 | 100 |
| [s08rs](https://jasonchiu1984.github.io/rust-note/#s08/rs) | 3 | 增加列印 | E0308 | 9 | 100 | 100 |
| [s09rs](https://jasonchiu1984.github.io/rust-note/#s09/rs) | 6 | 增加列印 | E0308 | 9 | 100 | 100 |
| [s10rs](https://jasonchiu1984.github.io/rust-note/#s10/rs) | 0 | 增加列印 | E0308 | 9 | 100 | 100 |
| [s11rs](https://jasonchiu1984.github.io/rust-note/#s11/rs) | 3 | 增加列印 | E0308 | 12 | 100 | 100 |
| [s12rs](https://jasonchiu1984.github.io/rust-note/#s12/rs) | n=7 | 增加列印 | E0308 | 6 | 100 | 100 |
| [s13rs](https://jasonchiu1984.github.io/rust-note/#s13/rs) | 42 | 增加列印 | E0308 | 9 | 100 | 100 |

### 第 14 組 · 13 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [s14rs](https://jasonchiu1984.github.io/rust-note/#s14/rs) | SKU-42 | 增加列印 | E0308 | 7 | 100 | 100 |
| [s15rs](https://jasonchiu1984.github.io/rust-note/#s15/rs) | 6 | 增加列印 | E0308 | 6 | 100 | 100 |
| [s16rs](https://jasonchiu1984.github.io/rust-note/#s16/rs) | 2 | 增加列印 | E0308 | 7 | 100 | 100 |
| [s17rs](https://jasonchiu1984.github.io/rust-note/#s17/rs) | 3 | 增加列印 | E0308 | 7 | 100 | 100 |
| [s18rs](https://jasonchiu1984.github.io/rust-note/#s18/rs) | A B | 增加列印 | E0308 | 7 | 100 | 100 |
| [s19rs](https://jasonchiu1984.github.io/rust-note/#s19/rs) | 1 | 增加列印 | E0308 | 7 | 100 | 100 |
| [s20rs](https://jasonchiu1984.github.io/rust-note/#s20/rs) | 2 | 增加列印 | E0308 | 6 | 100 | 100 |
| [s21rs](https://jasonchiu1984.github.io/rust-note/#s21/rs) | 3 | 增加列印 | E0308 | 7 | 100 | 100 |
| [s22rs](https://jasonchiu1984.github.io/rust-note/#s22/rs) | 7 | 增加列印 | E0308 | 9 | 100 | 100 |
| [s23rs](https://jasonchiu1984.github.io/rust-note/#s23/rs) | 7 | 增加列印 | E0308 | 7 | 100 | 100 |
| [s24rs](https://jasonchiu1984.github.io/rust-note/#s24/rs) | 0:A ↵ 1:B | 增加列印 | E0308 | 8 | 100 | 100 |
| [s25rs](https://jasonchiu1984.github.io/rust-note/#s25/rs) | 2 5 | 增加列印 | E0308 | 8 | 100 | 100 |
| [s26rs](https://jasonchiu1984.github.io/rust-note/#s26/rs) | 1 2 3 | 增加列印 | E0308 | 7 | 100 | 100 |

### 第 15 組 · 13 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [s27rs](https://jasonchiu1984.github.io/rust-note/#s27/rs) | 10 | 增加列印 | E0308 | 7 | 99 | 100 |
| [s28rs](https://jasonchiu1984.github.io/rust-note/#s28/rs) | 2 7 | 增加列印 | E0308 | 10 | 99 | 100 |
| [s29rs](https://jasonchiu1984.github.io/rust-note/#s29/rs) | 1 | 增加列印 | E0308 | 8 | 99 | 100 |
| [s30rs](https://jasonchiu1984.github.io/rust-note/#s30/rs) | 0 ↵ missing | 增加列印 | E0308 | 12 | 99 | 100 |
| [s31rs](https://jasonchiu1984.github.io/rust-note/#s31/rs) | 2 | 增加列印 | E0308 | 10 | 99 | 100 |
| [s32rs](https://jasonchiu1984.github.io/rust-note/#s32/rs) | 2 | 增加列印 | E0308 | 8 | 99 | 100 |
| [s33rs](https://jasonchiu1984.github.io/rust-note/#s33/rs) | 7 | 增加列印 | E0308 | 8 | 99 | 100 |
| [s34rs](https://jasonchiu1984.github.io/rust-note/#s34/rs) | 8 | 增加列印 | E0308 | 6 | 99 | 100 |
| [s35rs](https://jasonchiu1984.github.io/rust-note/#s35/rs) | A=3 | 增加列印 | E0308 | 13 | 99 | 100 |
| [s36rs](https://jasonchiu1984.github.io/rust-note/#s36/rs) | 6 | 增加列印 | E0308 | 14 | 99 | 100 |
| [s37rs](https://jasonchiu1984.github.io/rust-note/#s37/rs) | 5 | 增加列印 | E0308 | 15 | 99 | 100 |
| [s38rs](https://jasonchiu1984.github.io/rust-note/#s38/rs) | 7 A | 增加列印 | E0308 | 10 | 99 | 100 |
| [s39rs](https://jasonchiu1984.github.io/rust-note/#s39/rs) | 0 ↵ none | 增加列印 | E0308 | 13 | 99 | 100 |

### 第 16 組 · 13 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [s40rs](https://jasonchiu1984.github.io/rust-note/#s40/rs) | 3 ↵ invalid ↵ 2 | 增加列印 | E0308 | 16 | 100 | 100 |
| [s41rs](https://jasonchiu1984.github.io/rust-note/#s41/rs) | 8 ↵ invalid | 增加列印 | E0308 | 14 | 100 | 100 |
| [s42rs](https://jasonchiu1984.github.io/rust-note/#s42/rs) | count text | 增加列印 | E0308 | 17 | 100 | 100 |
| [s43rs](https://jasonchiu1984.github.io/rust-note/#s43/rs) | order.txt | 增加列印 | E0308 | 9 | 100 | 100 |
| [s44rs](https://jasonchiu1984.github.io/rust-note/#s44/rs) | closed | 增加列印 | E0308 | 10 | 100 | 100 |
| [s45rs](https://jasonchiu1984.github.io/rust-note/#s45/rs) | 北區 | 增加列印 | E0308 | 7 | 100 | 100 |
| [s46rs](https://jasonchiu1984.github.io/rust-note/#s46/rs) | 42 | 增加列印 | E0308 | 12 | 100 | 100 |
| [s47rs](https://jasonchiu1984.github.io/rust-note/#s47/rs) | full | 增加列印 | E0308 | 13 | 100 | 100 |
| [s48rs](https://jasonchiu1984.github.io/rust-note/#s48/rs) | 7 | 增加列印 | E0308 | 10 | 100 | 100 |
| [s49rs](https://jasonchiu1984.github.io/rust-note/#s49/rs) | 0 ↵ closed | 增加列印 | E0308 | 12 | 100 | 100 |
| [s50rs](https://jasonchiu1984.github.io/rust-note/#s50/rs) | 1 項測試 | 增至 2 項測試 | E0308 | 7 | 100 | 100 |
| [s51rs](https://jasonchiu1984.github.io/rust-note/#s51/rs) | 2 項測試 | 增至 3 項測試 | E0308 | 13 | 100 | 100 |
| [m01rs](https://jasonchiu1984.github.io/rust-note/#m01/rs) | 0 0 | 增加列印 | E0308 | 14 | 100 | 100 |

### 第 17 組 · 23 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [m02](https://jasonchiu1984.github.io/rust-note/#m02/src) | 6 項測試 | 增至 7 項測試 | E0308 | 137 | 100 | 100 |
| [m02rs](https://jasonchiu1984.github.io/rust-note/#m02/rs) | Confirmed | 增加列印 | E0308 | 38 | 100 | 100 |
| [m03](https://jasonchiu1984.github.io/rust-note/#m03/src) | 6 項測試 | 增設暫存表 | SqlInputError | 1 | 100 | 100 |
| [m03rs](https://jasonchiu1984.github.io/rust-note/#m03/rs) | reject | 增加列印 | E0308 | 20 | 100 | 100 |
| [m04](https://jasonchiu1984.github.io/rust-note/#m04/src) | 6 項測試 | 增至 7 項測試 | E0308 | 132 | 100 | 100 |
| [m04rs](https://jasonchiu1984.github.io/rust-note/#m04/rs) | 1 1 | 增加列印 | E0308 | 30 | 100 | 100 |
| [m05](https://jasonchiu1984.github.io/rust-note/#m05/src) | 6 項測試 | 增至 7 項測試 | E0308 | 107 | 100 | 100 |
| [m05rs](https://jasonchiu1984.github.io/rust-note/#m05/rs) | ok 2 2 | 增加列印 | E0308 | 42 | 100 | 100 |
| [m06](https://jasonchiu1984.github.io/rust-note/#m06/src) | 6 項測試 | 增至 7 項測試 | E0308 | 126 | 100 | 100 |
| [m06rs](https://jasonchiu1984.github.io/rust-note/#m06/rs) | held 2 3 | 增加列印 | E0308 | 38 | 100 | 100 |
| [m07](https://jasonchiu1984.github.io/rust-note/#m07/src) | 9 項測試 | 增至 10 項測試 | E0308 | 82 | 100 | 100 |
| [m07rs](https://jasonchiu1984.github.io/rust-note/#m07/rs) | 0 0 0 | 增加列印 | E0308 | 37 | 100 | 100 |
| [m08rs](https://jasonchiu1984.github.io/rust-note/#m08/rs) | AR | 增加列印 | E0308 | 37 | 100 | 100 |
| [m10rs](https://jasonchiu1984.github.io/rust-note/#m10/rs) | snapshot 3 | 增加列印 | E0308 | 31 | 100 | 100 |
| [m11](https://jasonchiu1984.github.io/rust-note/#m11/src) | 9 項測試 | 增設暫存表 | SqlInputError | 1 | 100 | 100 |
| [m11rs](https://jasonchiu1984.github.io/rust-note/#m11/rs) | 0 | 增加列印 | E0308 | 25 | 100 | 100 |
| [m12](https://jasonchiu1984.github.io/rust-note/#m12/src) | 9 項測試 | 指定 ASC | SqlInputError | 1 | 100 | 100 |
| [m12rs](https://jasonchiu1984.github.io/rust-note/#m12/rs) | A | 增加列印 | E0308 | 25 | 100 | 100 |
| [l01rs](https://jasonchiu1984.github.io/rust-note/#field/l01) | /articles/stock ↵ /articles/rust | 增加列印 | E0308 | 30 | 100 | 100 |
| [l02rs](https://jasonchiu1984.github.io/rust-note/#field/l02) | 2025-01-06  Δ 1.96%  MA3 102.00 | 增加列印 | E0308 | 29 | 100 | 100 |
| [l03rs](https://jasonchiu1984.github.io/rust-note/#field/l03) | 3 h  21.2–23.1 °C  1.7 mm | 增加列印 | E0308 | 40 | 100 | 100 |
| [l04rs](https://jasonchiu1984.github.io/rust-note/#field/l04) | 25.3 °C | 增加列印 | E0308 | 30 | 100 | 100 |
| [l05rs](https://jasonchiu1984.github.io/rust-note/#field/l05) | RX 65536  TX 65536  MaxMessage 0  MaxChunk 0 | 增加列印 | E0308 | 30 | 100 | 100 |

### 第 18 組 · 9 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [c15](https://jasonchiu1984.github.io/rust-note/#c15/read) | 33 項測試 | 套件說明 | TOML 表頭 | 1 | 100 | 100 |
| [c16](https://jasonchiu1984.github.io/rust-note/#c16/read) | 33 項測試 | 增至 34 項測試 | E0308 | 12 | 98 | 100 |
| [c23](https://jasonchiu1984.github.io/rust-note/#c23/read) | 33 項測試 | 增至 34 項測試 | E0308 | 78 | 98 | 100 |
| [c24](https://jasonchiu1984.github.io/rust-note/#c24/read) | 33 項測試 | 增至 34 項測試 | E0308 | 77 | 98 | 100 |
| [c25](https://jasonchiu1984.github.io/rust-note/#c25/read) | 33 項測試 | 增至 34 項測試 | E0308 | 75 | 98 | 100 |
| [c26](https://jasonchiu1984.github.io/rust-note/#c26/read) | "kind":"confirmed" · "sku":"A" · "sku":"B" | 增加列印 | Syntax error | 1 | 94 | 100 |
| [c27](https://jasonchiu1984.github.io/rust-note/#c27/read) | 14 項測試 | 增至 15 項測試 | E0308 | 258 | 98 | 100 |
| [c28](https://jasonchiu1984.github.io/rust-note/#c28/read) | 6 項測試 | 增至 7 項測試 | E0308 | 187 | 98 | 100 |
| [c29](https://jasonchiu1984.github.io/rust-note/#c29/read) | 3 項測試 | 增至 4 項測試 | E0308 | 84 | 98 | 100 |

### 第 19 組 · 8 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [c30](https://jasonchiu1984.github.io/rust-note/#c30/read) | 14 passed · 9 passed · e14 → 15 | 增加列印 | Syntax error | 1 | 100 | 100 |
| [c31](https://jasonchiu1984.github.io/rust-note/#c31/read) | 33 項測試 | 元件排序 | TOML 表頭 | 1 | 97 | 100 |
| [c41](https://jasonchiu1984.github.io/rust-note/#c41/read) | parse: 28 rows · batch: 169 rows · queue: 64 rows · queue: 0 rows x 3 OK | 增加列印 | NameError | 1 | 100 | 100 |
| [c45](https://jasonchiu1984.github.io/rust-note/#c45/read) | HTTP demo OK | 增加列印 | NameError | 1 | 100 | 100 |
| [m01](https://jasonchiu1984.github.io/rust-note/#m01/src) | 33 項測試 | 增至 34 項測試 | E0308 | 12 | 100 | 100 |
| [m03go](https://jasonchiu1984.github.io/rust-note/#m03/go) | reject | 增加列印 | undefined: missingAuditInput | 38 | 100 | 100 |
| [m04go](https://jasonchiu1984.github.io/rust-note/#m04/go) | 1 1 | 增加列印 | undefined: missingAuditInput | 47 | 100 | 100 |
| [m06go](https://jasonchiu1984.github.io/rust-note/#m06/go) | held 2 3 | 增加列印 | undefined: missingAuditInput | 65 | 100 | 100 |

### 第 20 組 · 9 題

| 入口 | 原版輸出或驗收項目 | 修改 | 觸發錯誤 | 跳至行號 | 初評 | 複核後 |
|---|---|---|---|---:|---:|---:|
| [m08](https://jasonchiu1984.github.io/rust-note/#m08/src) | 33 項測試 | 增至 34 項測試 | E0308 | 78 | 100 | 100 |
| [m09](https://jasonchiu1984.github.io/rust-note/#m09/src) | 33 項測試 | 增至 34 項測試 | E0308 | 77 | 100 | 100 |
| [m09go](https://jasonchiu1984.github.io/rust-note/#m09/go) | 503 busy | 增加列印 | undefined: missingAuditInput | 33 | 100 | 100 |
| [m09rs](https://jasonchiu1984.github.io/rust-note/#m09/rs) | 503 busy | 增加列印 | E0308 | 25 | 100 | 100 |
| [m10](https://jasonchiu1984.github.io/rust-note/#m10/src) | 33 項測試 | 增至 34 項測試 | E0308 | 75 | 100 | 100 |
| [m11go](https://jasonchiu1984.github.io/rust-note/#m11/go) | 0 | 增加列印 | undefined: missingAuditInput | 50 | 100 | 100 |
| [m12go](https://jasonchiu1984.github.io/rust-note/#m12/go) | A | 增加列印 | undefined: missingAuditInput | 48 | 100 | 100 |
| [l04net](https://jasonchiu1984.github.io/rust-note/#field/l04) | 00 07 00 00 00 05 01 03 02 00 fd · 25.3 °C | 增加列印 | NameError | 1 | 100 | 100 |
| [l05net](https://jasonchiu1984.github.io/rust-note/#field/l05) | Good 25.3 °C · SourceTimestamp | 增加列印 | NameError | 1 | 100 | 100 |
