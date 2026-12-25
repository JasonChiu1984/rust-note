-- 僅供 v1 新資料庫或同版重開。所有欄位以 STRICT 約束儲存類型。
CREATE TABLE IF NOT EXISTS stock(
    sku TEXT PRIMARY KEY,
    available INTEGER NOT NULL CHECK(available >= 0),
    held INTEGER NOT NULL CHECK(held >= 0),
    sold INTEGER NOT NULL CHECK(sold >= 0),
    CHECK (available + held + sold <= 1000000000)
) STRICT;
CREATE TABLE IF NOT EXISTS receipts(
    id TEXT PRIMARY KEY,
    sku TEXT NOT NULL REFERENCES stock(sku),
    qty INTEGER NOT NULL CHECK(qty > 0)
) STRICT;
CREATE TABLE IF NOT EXISTS orders(
    id TEXT PRIMARY KEY,
    request TEXT NOT NULL,
    expires INTEGER NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('held','confirmed','cancelled','expired'))
) STRICT;
CREATE INDEX IF NOT EXISTS due ON orders(status,expires,id);
CREATE TABLE IF NOT EXISTS ledger(
    seq INTEGER PRIMARY KEY,
    reference TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('receive','held','confirmed','cancelled','expired')),
    sku TEXT NOT NULL REFERENCES stock(sku),
    da INTEGER NOT NULL,
    dh INTEGER NOT NULL,
    ds INTEGER NOT NULL,
    at INTEGER NOT NULL,
    UNIQUE(kind,reference,sku)
) STRICT;
CREATE INDEX IF NOT EXISTS per_sku ON ledger(sku,seq);
PRAGMA user_version=1;
-- 應用識別碼 HBR1。此處僅防誤用，無法阻止有檔案權限者改動結構。
PRAGMA application_id=0x48425231;
CREATE TRIGGER ledger_no_update BEFORE UPDATE ON ledger
BEGIN SELECT RAISE(ABORT,'ledger is append-only'); END;
CREATE TRIGGER ledger_no_delete BEFORE DELETE ON ledger
BEGIN SELECT RAISE(ABORT,'ledger is append-only'); END;
