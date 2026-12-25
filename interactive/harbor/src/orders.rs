use crate::{Store, domain::*, stock::record};
use rusqlite::{Connection, OptionalExtension, Transaction, params};

fn load(c: &Connection, id: &str) -> Result<Option<Order>> {
    let row = c
        .query_row(
            "SELECT request,expires,status FROM orders WHERE id=?",
            [id],
            |r| Ok((r.get::<_, String>(0)?, r.get(1)?, r.get::<_, String>(2)?)),
        )
        .optional()?;
    let Some((json, expires, status)) = row else {
        return Ok(None);
    };
    let request: Hold = serde_json::from_str(&json).map_err(|_| Error::Internal)?;
    if request.id != id || request.check().is_err() {
        return Err(Error::Internal);
    }
    let status = match status.as_str() {
        "held" => Status::Held,
        "confirmed" => Status::Confirmed,
        "cancelled" => Status::Cancelled,
        "expired" => Status::Expired,
        _ => return Err(Error::Internal),
    };
    Ok(Some(Order {
        request,
        expires,
        status,
    }))
}
fn transition(tx: &Transaction<'_>, id: &str, action: Action, now: i64) -> Result<Order> {
    let mut order = load(tx, id)?.ok_or(Error::Missing)?;
    let next = order.next(action, now)?;
    if next == order.status {
        return Ok(order);
    }
    let kind = match next {
        Status::Confirmed => "confirmed",
        Status::Expired => "expired",
        Status::Cancelled => "cancelled",
        Status::Held => return Err(Error::Internal),
    };
    for Line { sku, qty } in &order.request.lines {
        let (a, s) = if next == Status::Confirmed {
            (0, *qty)
        } else {
            (*qty, 0)
        };
        if tx.execute(
            "UPDATE stock SET available=available+?,held=held-?,sold=sold+?
            WHERE sku=? AND held>=?",
            params![a, qty, s, sku, qty],
        )? != 1
        {
            return Err(Error::Internal);
        }
        record(tx, id, kind, sku, [a, -qty, s], now)?;
    }
    tx.execute("UPDATE orders SET status=? WHERE id=?", params![kind, id])?;
    order.status = next;
    Ok(order)
}
impl Store {
    pub fn order(&self, id: &str) -> Result<Order> {
        validate_key(id)?;
        load(&self.connect()?, id)?.ok_or(Error::Missing)
    }
    pub fn hold(&self, mut req: Hold) -> Result<Order> {
        req.check()?;
        req.lines.sort_unstable_by(|a, b| a.sku.cmp(&b.sku));
        self.write(|tx, now| {
            if let Some(old) = load(tx, &req.id)? {
                if old.request.lines != req.lines || old.request.ttl != req.ttl {
                    return Err(Error::Reused);
                }
                return Ok(old);
            }
            let expires = now.checked_add(req.ttl).ok_or(Error::Internal)?;
            for Line { sku, qty } in &req.lines {
                // 條件和扣減在同一指令。任一品項失敗，整個交易回滾。
                let n = tx.execute(
                    "UPDATE stock SET available=available-?,held=held+?
                    WHERE sku=? AND available>=?",
                    params![qty, qty, sku, qty],
                )?;
                if n == 0 {
                    return Err(Error::Shortage);
                }
                record(tx, &req.id, "held", sku, [-qty, *qty, 0], now)?;
            }
            let json = serde_json::to_string(&req).map_err(|_| Error::Internal)?;
            tx.execute(
                "INSERT INTO orders VALUES(?,?,?,'held')",
                params![req.id, json, expires],
            )?;
            Ok(Order {
                request: req,
                expires,
                status: Status::Held,
            })
        })
    }
    pub fn change(&self, id: &str, action: Action) -> Result<Order> {
        validate_key(id)?;
        self.write(|tx, now| transition(tx, id, action, now))
    }
    /// 每批最多 50 張。外層定時器負責下一批。
    pub fn sweep(&self) -> Result<usize> {
        self.write(|tx, now| {
            let mut stmt = tx.prepare(
                "SELECT id FROM orders WHERE status='held' AND expires<=?
                ORDER BY expires,id LIMIT 50",
            )?;
            let ids = stmt
                .query_map([now], |r| r.get::<_, String>(0))?
                .collect::<rusqlite::Result<Vec<_>>>()?;
            for id in &ids {
                transition(tx, id, Action::Expire, now)?;
            }
            Ok(ids.len())
        })
    }
}
