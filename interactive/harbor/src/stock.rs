use crate::{Store, domain::*};
use rusqlite::{Connection, OptionalExtension, params};

fn lookup(c: &Connection, sku: &str) -> Result<Inventory> {
    c.query_row(
        "SELECT sku,available,held,sold FROM stock WHERE sku=?",
        [sku],
        |r| {
            Ok(Inventory {
                sku: r.get(0)?,
                available: r.get(1)?,
                held: r.get(2)?,
                sold: r.get(3)?,
            })
        },
    )
    .optional()?
    .ok_or(Error::Missing)
}
pub(crate) fn record(
    c: &Connection,
    id: &str,
    kind: &str,
    sku: &str,
    delta: [i64; 3],
    now: i64,
) -> Result<()> {
    let [da, dh, ds] = delta;
    c.execute(
        "INSERT INTO ledger(reference,kind,sku,da,dh,ds,at) VALUES(?,?,?,?,?,?,?)",
        params![id, kind, sku, da, dh, ds, now],
    )?;
    Ok(())
}
impl Store {
    pub fn stock(&self, sku: &str) -> Result<Inventory> {
        validate_key(sku)?;
        lookup(&self.connect()?, sku)
    }
    /// 收貨單號可重試。回傳目前庫存，重送時庫存可能已和首次不同。
    pub fn receive(&self, id: &str, line: &Line) -> Result<Inventory> {
        validate_key(id)?;
        line.check()?;
        self.write(|tx, now| {
            let old = tx
                .query_row("SELECT sku,qty FROM receipts WHERE id=?", [id], |r| {
                    Ok(Line {
                        sku: r.get(0)?,
                        qty: r.get(1)?,
                    })
                })
                .optional()?;
            let Line { sku, qty } = line;
            if let Some(saved) = old {
                if &saved != line {
                    return Err(Error::Reused);
                }
            } else {
                let n = tx.execute(
                    "INSERT INTO stock VALUES(?,?,0,0)
                    ON CONFLICT(sku) DO UPDATE SET available=available+excluded.available
                    WHERE available+held+sold+excluded.available<=1000000000",
                    params![sku, qty],
                )?;
                if n == 0 {
                    return Err(Error::Capacity);
                }
                tx.execute("INSERT INTO receipts VALUES(?,?,?)", params![id, sku, qty])?;
                record(tx, id, "receive", sku, [*qty, 0, 0], now)?;
            }
            lookup(tx, sku)
        })
    }
    pub fn events(&self, after: i64) -> Result<Vec<Movement>> {
        if after < 0 {
            return Err(Error::Invalid);
        }
        let c = self.connect()?;
        let mut stmt = c.prepare(
            "SELECT seq,reference,kind,sku,da,dh,ds,at
            FROM ledger WHERE seq>? ORDER BY seq LIMIT 100",
        )?;
        let rows = stmt.query_map([after], |r| {
            Ok(Movement {
                seq: r.get(0)?,
                reference: r.get(1)?,
                kind: r.get(2)?,
                sku: r.get(3)?,
                available: r.get(4)?,
                held: r.get(5)?,
                sold: r.get(6)?,
                at: r.get(7)?,
            })
        })?;
        Ok(rows.collect::<rusqlite::Result<_>>()?)
    }
    /// 單一 SELECT 保持同一讀取快照，回報帳面和流水加總不同的品項。
    pub fn discrepancies(&self) -> Result<Vec<String>> {
        let c = self.connect()?;
        let mut stmt = c.prepare(include_str!("audit.sql"))?;
        Ok(stmt
            .query_map([], |r| r.get(0))?
            .collect::<rusqlite::Result<_>>()?)
    }
}
