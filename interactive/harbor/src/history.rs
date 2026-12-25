//! 從流水重建某個序號以前（含）的庫存，供事故排查使用。
use crate::{
    Store,
    domain::{Error, Inventory, Result},
};
use std::collections::BTreeMap;
impl Store {
    pub fn snapshot(&self, through: i64) -> Result<Vec<Inventory>> {
        if through < 0 {
            return Err(Error::Invalid);
        }
        let mut cursor = 0;
        let mut stock = BTreeMap::new();
        // ledger 僅追加。在第一個讀取快照固定上限，避免追趕持續寫入的新事件。
        let high: i64 =
            self.connect()?
                .query_row("SELECT COALESCE(MAX(seq),0) FROM ledger", [], |row| {
                    row.get(0)
                })?;
        let end = through.min(high);
        while cursor < end {
            let page = self.events(cursor)?;
            if page.is_empty() {
                return Err(Error::Internal);
            }
            for e in page {
                if e.seq > end {
                    return Ok(stock.into_values().collect());
                }
                cursor = e.seq;
                let item = stock.entry(e.sku.clone()).or_insert_with(|| Inventory {
                    sku: e.sku,
                    available: 0,
                    held: 0,
                    sold: 0,
                });
                for (value, delta) in [
                    (&mut item.available, e.available),
                    (&mut item.held, e.held),
                    (&mut item.sold, e.sold),
                ] {
                    *value = value
                        .checked_add(delta)
                        .filter(|n| *n >= 0)
                        .ok_or(Error::Internal)?;
                }
            }
        }
        Ok(stock.into_values().collect())
    }
}

#[derive(serde::Serialize, Debug)]
pub struct Report {
    pub requested: i64,
    pub through: i64,
    pub stock: Vec<Inventory>,
}
impl Store {
    /// 找出不大於要求序號的最後一個完整提交。v1 歷史無法精確分組。
    pub fn committed(&self, requested: i64) -> Result<Report> {
        if requested < 0 {
            return Err(Error::Invalid);
        }
        let (through, base): (i64, i64) = self.connect()?.query_row(
            "SELECT COALESCE((SELECT MAX(seq) FROM commit_ends WHERE seq<=?),0),
                    COALESCE((SELECT seq FROM commit_ends WHERE baseline=1),0)",
            [requested],
            |r| Ok((r.get(0)?, r.get(1)?)),
        )?;
        if requested > 0 && requested < base {
            return Err(Error::UnknownBoundary);
        }
        Ok(Report {
            requested,
            through,
            stock: self.snapshot(through)?,
        })
    }
}
