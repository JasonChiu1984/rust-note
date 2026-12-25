# Python、Go 與 Rust 常用語法轉移速查

以下是可查找的語法片段。各列獨立，省略匯入、外層函式、迴圈本體及部分錯誤處理。箭頭 → 分開兩個依序執行的敘述。Python 使用 3.12，T 代表預先宣告的 TypeVar，Final 為靜態提示。Go 使用 1.24，短宣告置於函式內。Rust 在 Result 上用 ? 會傳遞錯誤，在 Option 上用 ? 會傳遞 None，外層回傳型別需相容。英文分號在 Rust 用於結束敘述，片段中的全形分號分隔不同寫法。容器皆假設長度和元素型別適合該列。

## 變數與流程

|用途|Python|Go|Rust|
|---|---|---|---|
|[01 不可重新賦值的意圖](atlas/Atlas.html#s01)|`n: Final = 3`|`const n = 3`|`let n = 3;`|
|[02 可變計數器](atlas/Atlas.html#s02)|`n = 0`|`n := 0`|`let mut n = 0;`|
|[03 整數型別](atlas/Atlas.html#s03)|`n: int = 3`|`var n int64 = 3`|`let n: i64 = 3;`|
|[04 增量](atlas/Atlas.html#s04)|`n += 1`|`n++`|`n += 1;`|
|[05 交換兩值](atlas/Atlas.html#s05)|`a, b = b, a`|`a, b = b, a`|`std::mem::swap(&mut a, &mut b);`|
|[06 且、或、否](atlas/Atlas.html#s06)|`and / or / not`|`&& / \|\| / !`|`&& / \|\| / !`|
|[07 條件賦值](atlas/Atlas.html#s07)|`fee = 0 if free else 80`|`fee := 80 → if free { fee = 0 }`|`let fee = if free { 0 } else { 80 };`|
|[08 排除上界](atlas/Atlas.html#s08)|`for i in range(3):`|`for i := 0; i < 3; i++ {`|`for i in 0..3 {`|
|[09 包含上界](atlas/Atlas.html#s09)|`for i in range(1, 4):`|`for i := 1; i <= 3; i++ {`|`for i in 1..=3 {`|
|[10 條件迴圈](atlas/Atlas.html#s10)|`while n > 0:`|`for n > 0 {`|`while n > 0 {`|
|[11 無限迴圈](atlas/Atlas.html#s11)|`while True:`|`for {`|`loop {`|
|[12 輸出變數](atlas/Atlas.html#s12)|`print(f"n={n}")`|`fmt.Printf("n=%d\n", n)`|`println!("n={n}");`|

變數與流程｜讀第 1、2、9 節。在 e01 把門檻設為嚴格大於 1000，斷言與輸出要一起核對。輸入為總額 1000 時，金額應由 1000 變成 1080。Python 的 int 沒有固定寬度，Go 的 int 依平台而定，Rust 的 i64 有固定範圍。

## 字串、數字與容器

|用途|Python|Go|Rust|
|---|---|---|---|
|[13 字串轉整數](atlas/Atlas.html#s13)|`n = int(s)`|`n, err := strconv.Atoi(s)`|`let n = s.parse::<i64>()?;`|
|[14 數字轉字串](atlas/Atlas.html#s14)|`str(n)`|`strconv.Itoa(n)`|`n.to_string()`|
|[15 UTF-8 位元組數](atlas/Atlas.html#s15)|`len(s.encode("utf-8"))`|`len(s)`|`s.len()`|
|[16 Unicode 碼位數](atlas/Atlas.html#s16)|`len(s)`|`utf8.RuneCountInString(s)`|`s.chars().count()`|
|[17 依逗號分割](atlas/Atlas.html#s17)|`s.split(",")`|`strings.Split(s, ",")`|`s.split(',').collect::<Vec<_>>()`|
|[18 移除首尾空白](atlas/Atlas.html#s18)|`s.strip()`|`strings.TrimSpace(s)`|`s.trim()`|
|[19 檢查前綴](atlas/Atlas.html#s19)|`s.startswith("A")`|`strings.HasPrefix(s, "A")`|`s.starts_with('A')`|
|[20 建立序列](atlas/Atlas.html#s20)|`xs = [1, 2]`|`xs := []int{1, 2}`|`let mut xs = vec![1, 2];`|
|[21 尾端加入](atlas/Atlas.html#s21)|`xs.append(3)`|`xs = append(xs, 3)`|`xs.push(3);`|
|[22 第一個元素](atlas/Atlas.html#s22)|`xs[0] if xs else None`|`if len(xs) > 0 { _ = xs[0] }`|`xs.first()`|
|[23 中間兩項](atlas/Atlas.html#s23)|`xs[1:3]`|`xs[1:3]`|`&xs[1..3]`|
|[24 遍歷索引與值](atlas/Atlas.html#s24)|`for i, v in enumerate(xs):`|`for i, v := range xs {`|`for (i, v) in xs.iter().enumerate() {`|
|[25 篩正數](atlas/Atlas.html#s25)|`[x for x in xs if x > 0]`|`for _, x := range xs { if x > 0 { ys = append(ys, x) } }`|`xs.iter().copied().filter(\|x\| *x > 0).collect::<Vec<_>>()`|
|[26 排序整數](atlas/Atlas.html#s26)|`xs.sort()`|`slices.Sort(xs)`|`xs.sort_unstable();`|
|[27 加總](atlas/Atlas.html#s27)|`sum(xs)`|`for _, x := range xs { sum += x }`|`xs.iter().sum::<i32>()`|
|[28 建映射](atlas/Atlas.html#s28)|`m: dict[str, int] = {}`|`m := make(map[string]int)`|`let mut m = HashMap::<String, i32>::new();`|
|[29 查鍵是否存在](atlas/Atlas.html#s29)|`k in m`|`_, ok := m[k]`|`m.contains_key(&k)`|
|[30 查值與缺值](atlas/Atlas.html#s30)|`m.get(k)`|`v, ok := m[k]`|`m.get(&k)`|
|[31 計次](atlas/Atlas.html#s31)|`m[k] = m.get(k, 0) + 1`|`m[k]++`|`*m.entry(k).or_default() += 1;`|
|[32 集合去重](atlas/Atlas.html#s32)|`set(xs)`|`用 map[int]struct{} 記錄鍵`|`xs.into_iter().collect::<HashSet<_>>()`|

字串與容器｜讀第 3、4、7、35–37 節。對字串「北區」手算 UTF-8 為 6 位元組、2 個碼位。取索引 1 到 3 時，Python 會截短超界的結尾，Go 和 Rust 須事先確保邊界有效。Rust 的 xs.first() 取得 Option<&T>，若需要擁有值，對 Copy 元素用 copied()。計次那列的 Rust entry(k) 會取得 String 所有權，後面要再用鍵時先調整資料流。

## 函式、型別與錯誤

|用途|Python|Go|Rust|
|---|---|---|---|
|[33 加法函式](atlas/Atlas.html#s33)|`def add(a: int, b: int) -> int: return a + b`|`func add(a, b int) int { return a + b }`|`fn add(a: i32, b: i32) -> i32 { a + b }`|
|[34 函式值](atlas/Atlas.html#s34)|`lambda x: x + 1`|`func(x int) int { return x + 1 }`|`\|x: i32\| x + 1`|
|[35 資料結構](atlas/Atlas.html#s35)|`@dataclass 搭配 class Item`|`type Item struct { Qty int }`|`struct Item { qty: i32 }`|
|[36 讀取方法](atlas/Atlas.html#s36)|`def qty(self):`|`func (i Item) QtyValue() int {`|`fn qty(&self) -> i32 {`|
|[37 原地修改方法](atlas/Atlas.html#s37)|`def apply(self, n):`|`func (i *Item) Apply(n int) {`|`fn apply(&mut self, n: i32) {`|
|[38 泛型身分函式](atlas/Atlas.html#s38)|`def identity(x: T) -> T: return x`|`func identity[T any](x T) T { return x }`|`fn identity<T>(x: T) -> T { x }`|
|[39 可能缺值](atlas/Atlas.html#s39)|`int \| None`|`指標 *int 或 (int, bool)`|`Option<i32>`|
|[40 可失敗回傳](atlas/Atlas.html#s40)|`raise ValueError(...)`|`return 0, err`|`Err(error)`|
|[41 傳遞失敗](atlas/Atlas.html#s41)|`例外向外傳播`|`if err != nil { return err }`|`operation()?;`|
|[42 分支與模式](atlas/Atlas.html#s42)|`match value:`|`switch v := value.(type) {`|`match value {`|
|[43 匯入符號](atlas/Atlas.html#s43)|`from pathlib import Path`|`import "path/filepath"`|`use std::path::Path;`|

函式與錯誤｜讀第 4、6、8、32–34 節。第 4 節的 decode 缺少分隔符就回 None。第 34 節的 parse 要說明失敗原因，將相同情況轉為 Err("shape")。兩者都使用問號，但回傳契約不同。Python 使用例外時要確認捕捉位置，Go 要檢查 err，不能把失敗時的零值當成有效數量。

## 資源、並行與測試

|用途|Python|Go|Rust|
|---|---|---|---|
|[44 資源清理](atlas/Atlas.html#s44)|`with open(path) as f:`|`成功開檔後 defer f.Close()`|`檔案離開作用域執行 Drop`|
|[45 讀 UTF-8 文字檔](atlas/Atlas.html#s45)|`Path(p).read_text(encoding="utf-8")`|`b, err := os.ReadFile(p)`|`std::fs::read_to_string(p)?`|
|[46 排程工作](atlas/Atlas.html#s46)|`asyncio.create_task(work())`|`go work()`|`tokio::spawn(work())`|
|[47 容量二的佇列](atlas/Atlas.html#s47)|`asyncio.Queue(maxsize=2)`|`make(chan int, 2)`|`tokio::sync::mpsc::channel::<i32>(2)`|
|[48 發送](atlas/Atlas.html#s48)|`await q.put(x)`|`ch <- x`|`tx.send(x).await?`|
|[49 接收](atlas/Atlas.html#s49)|`x = await q.get()`|`x, ok := <-ch`|`let x = rx.recv().await;`|
|[50 測試相等](atlas/Atlas.html#s50)|`self.assertEqual(got, want)`|`if got != want { t.Fatal(got) }`|`assert_eq!(got, want);`|
|[51 執行測試](atlas/Atlas.html#s51)|`python3 s51/main.py`|`go test ./...`|`cargo test --locked`|

並行與測試｜讀第 10–12、38–41 節。零容量在不同 API 的行為差異見第 11 節。執行 python3 migration/verify.py，最後一組應是 queue: 0 rows x 3 OK。若未關閉通道，空輸入也可能超時。第 50 列的 Python 寫法用於 unittest.TestCase，單獨使用 assert 可能被最佳化模式略過。第 51 列的三個命令都從 atlas 目錄執行。Python 直接執行 s51/main.py，預設 unittest 探索會漏掉這個檔名。Go 若只測第 51 組，請用 go test -count=1 -v ./s51。Rust 可用 cargo test --locked --test s51。三者都應通過兩個案例。外層 migration 的 Go 檔案則由三語驗證器各自建置。

Go 和 Rust 的 if 條件必須是布林值。Python 可用物件的真值判斷，且 and 與 or 可以回傳原運算元。Rust 的 let 允許遮蔽，並不等同編譯期常數。Go 的 const 只適用可表示為常數的值。整數排序若要保留同鍵次序，改用穩定排序。Go ReadFile 回傳位元組，需另外檢查 UTF-8。Go switch 的型別分派限介面值。

## 同樣的語法可能有不同的行為

### 01　整數與表達式｜一張免運報價單

Python　`n = int(s)；def quote(cents: int, units: int) -> int | None`  
Go　`n, err := strconv.ParseUint(s, 10, 32)；if err != nil { return err }；total, ok := quote(uint32(n), 4)`  
Rust　`let n = s.parse::<u32>()?；fn quote(cents: u32, units: u32) -> Option<u32>`

Python 的型別註記不會檢查傳入值，int 可以超過 32 位元。Go 的 ParseUint 限制 32 位仍回傳 uint64，先處理 err 再轉為 uint32。此處假設呼叫端回傳 error，quote 接受兩個 uint32 並回傳 (uint32, bool)。乘法前可用 units != 0 且 cents > math.MaxUint32 / units 預先拒絕溢位，加運費也要檢查。Rust 在一般運算中是否檢查溢位取決於編譯設定，財務邏輯明確用 checked_mul。parse 的問號位於回傳 Result 的外層，若要在 Option 函式內使用，先考慮是否可接受用 .ok()? 捨棄原因。

### 02　所有權｜誰釋放商品代碼

Python　`alias = items；duplicate = items.copy()`  
Go　`alias := items；duplicate := slices.Clone(items)`  
Rust　`let moved = items；let copy = moved.clone()`

對 list 和 slice，第一式都可能讓兩個名稱看到相同元素。Rust 的 Vec 被移動後只剩新擁有者可用。若元素是 Arc，複製 Vec 後兩邊仍共享 Arc 指向的物件。先畫出誰能改動誰，再選擇複製深度。第 35–37 節以失敗回滾驗證。

### 03　借用與切片｜失敗時保留原值

Python　`part = items[:2]；items[:2] = updated`  
Go　`part := items[:2]；copy(items[:2], updated)`  
Rust　`let part = &mut items[..2]；part.copy_from_slice(updated)`

Python 的 list 切片複製外層，Go 的切片與 Rust 的借用切片都查看原本元素。Go 的 append 可能改用新陣列，Rust 切片本身不能成長。Rust 的 copy_from_slice 要求等長且元素為 Copy。來源更短時 Go 的 copy 只複製較短長度，Python 切片指派甚至會改變長度。

### 04　生命週期｜零複製解析儲位標籤

Python　`zone, sep, sku = raw.partition('/')`  
Go　`zone, sku, ok := strings.Cut(raw, "/")`  
Rust　`let (zone, sku) = raw.split_once('/')?`

這裡的 split_once 回傳 Option，問號用在第 4 節回傳 Option 的 decode。若要在 Result 函式內使用，請先用 ok_or 指定錯誤。Python 的 str 長度以 Unicode 碼位計算。Go 的 len(string) 與 Rust 的 str.len() 都以位元組為單位。Go 的字串可能含非法 UTF-8，Rust 的 &str 保證有效。在處理檔案位元組時，先決定是否拒絕不合法字元。不要把人眼感知的字形數和 chars().count() 混用。

### 05　列舉與模式匹配｜鎖定的貨格

Python　`match slot 搭配 case Open(n) 及 case Locked()`  
Go　`switch v := slot.(type) 搭配 case Open 與 default`  
Rust　`match slot 搭配 Slot::Open(n) 與 Slot::Locked`

Python 類別模式取決於可解構的欄位，Go 的型別 switch 需要介面值，兩者都可能遺漏新狀態。Rust 封閉列舉若不用萬用分支，新增變體會讓舊 match 失去窮盡性。把確認、取消、逾期轉移逐格列出來再寫守衛，可減少漏判。

### 06　Result 與錯誤鏈｜解析失敗或超出上限

Python　`try / except ValueError as exc；raise AmountError() from exc`  
Go　`if err != nil { return 0, fmt.Errorf("amount: %w", err) }`  
Rust　`let n = s.parse::<u16>()?；map_err 用於局部轉換`

Python 例外可穿越多層呼叫。Go 顯式回傳零值和錯誤，包裝後可用 errors.Is 或 As。Rust 的 Result 在同一時間只持有成功或失敗其中一個變體。問號在目前函式或閉包中提早返回，呼叫端仍需處理失敗。把可預期的無資料與資料庫失敗分成 Result<Option<T>, E>。

### 07　迭代器與集合｜合併重複揀貨單

Python　`totals[sku] = totals.get(sku, 0) + qty`  
Go　`totals := make(map[string]int)；totals[sku] += qty`  
Rust　`*totals.entry(sku).or_insert(0) += qty`

Python dict 保留插入順序。Go map 和 Rust HashMap 不保證遍歷順序。需要固定鍵序可在 Rust 使用 BTreeMap。Go nil map 可讀但寫入會 panic，Python 的 get 對值為 None 的鍵不會回退到預設值，Rust 的 get 回 Option<&V> 可清楚區分缺鍵。

### 08　泛型與 trait｜可替換的限購政策

Python　`class Policy(Protocol) 定義 accepts(self, n: int) -> bool`  
Go　`type Policy interface { Accepts(uint32) bool }`  
Rust　`trait Policy { fn accepts(&self, n: u32) -> bool; }`

Python Protocol 靠靜態工具檢查結構。Go 的方法集隱式滿足介面，指標接收者會影響哪些型別可指派。Rust 一般需明確 impl，孤兒規則限制替外部型別實作外部 trait，可用本地 newtype 包裝。編譯期可知型別時先用泛型，有混合型別集合時檢查 trait 是否可用於 dyn。

### 09　閉包與捕獲｜把批次所有權交給工作

Python　`add = lambda n: picked.append(n)`  
Go　`add := func(n int) { picked = append(picked, n) }`  
Rust　`let mut add = |n| picked.push(n)`

Python 閉包常延後查找外層名稱，迴圈中建立閉包若想記住每輪值可用預設參數。Go 1.22 起採新版語言語意時，用 := 宣告的迴圈變數逐輪獨立，重用已存在的變數仍須小心。Rust 先看閉包如何捕獲，再看呼叫時是否移出值。move 捕獲不保證資料內沒有短期引用。

### 10　Arc 與 Mutex｜避免最後兩件賣兩次

Python　`with lock 包圍檢查與修改`  
Go　`mu.Lock() 後 defer mu.Unlock()`  
Rust　`let mut guard = shared.lock().unwrap()`

Python context manager 離開區塊時釋放資源。Go 的 defer 要等包住它的函式返回，放在長迴圈內可能延後解鎖。Rust 守衛在作用域結束時析構，必要時可用 drop 提前釋放。同步鎖不要跨越 await，先把結果複製出來再進行網路操作。

### 11　有界通道｜背壓與自然關閉

Python　`q = queue.Queue(maxsize=2)；q.put(job)`  
Go　`jobs := make(chan Job, 2)；jobs <- job`  
Rust　`let (tx, rx) = sync_channel(2)；tx.send(job)`

容量 0 的 Python 標準 Queue 不設上限。Go 的無緩衝通道與 Rust 的 sync_channel(0) 要等收發雙方會合。Tokio 的 mpsc::channel(0) 則會 panic。移植前先寫出滿載時要等待、丟棄還是立刻回 Busy，這三種策略對延遲和資料完整性有不同影響。

### 12　非同步任務｜單一持有者處理請求

Python　`task = asyncio.create_task(work())；await task`  
Go　`go work(ctx)；用通道或 WaitGroup 等待`  
Rust　`let task = tokio::spawn(work())；task.await?`

Python 直接呼叫 async 函式產生 coroutine，Rust async fn 產生 Future，都需由事件迴圈或執行器推進。Go 的 go 敘述立即排程。Go context 取消、Python Task.cancel 和 Tokio abort 都不等於資料庫回滾。Rust 丟棄 JoinHandle 通常會讓任務繼續執行，需另訂停止協議。

### 13　Serde 與 JSON｜讓資料契約可測試

Python　`obj = json.loads(raw)；obj.get("qty", 0)`  
Go　`dec := json.NewDecoder(r)；dec.DisallowUnknownFields()`  
Rust　`let row: Input = serde_json::from_str(raw)?`

Python dict 預設不驗證欄位。Go 若需區分整數零值和缺值，可用 *int，但缺值與顯式 null 仍可能同為 nil。Rust Option<T> 也常合併缺欄及 null。更新 API 若必須區分「保持、清除、設定」三種意圖，應顯式建模並為各種輸入寫測試。

### 14　串流輸入｜指出第一筆錯誤的行號

Python　`with open(path, encoding="utf-8") as f；for row in f`  
Go　`scanner := bufio.NewScanner(r)；結束時檢查 scanner.Err()`  
Rust　`for row in reader.lines()；以 row? 傳遞讀取錯誤`

Python 文字模式可做通用換行轉換。Go Scanner 有預設 token 上限，Rust lines 並未限制單行大小。跨語言檔案協議應先明訂 UTF-8、換行、最大行長及無效列策略。第 32–34 節只在規定的共同輸入域中比較，若接收不可信串流應先限制每行位元組數。
