//! 純領域規則。時間一律用 Unix 秒，數量用有號整數搭配範圍檢查。
use serde::{Deserialize, Serialize};
use std::collections::BTreeSet;
use thiserror::Error;

#[derive(Debug, Error)]
pub enum Error {
    #[error("v1 database: stop writers, back up, then run harbor upgrade")]
    Upgrade,
    #[error("unknown pre-upgrade transaction boundary")]
    UnknownBoundary,
    #[error("invalid input")]
    Invalid,
    #[error("not found")]
    Missing,
    #[error("insufficient inventory")]
    Shortage,
    #[error("key reused for different request")]
    Reused,
    #[error("illegal transition or expired hold")]
    Conflict,
    #[error("inventory capacity exceeded")]
    Capacity,
    #[error("busy")]
    Busy,
    #[error("storage failure")]
    Storage(#[from] rusqlite::Error),
    #[error("internal failure")]
    Internal,
}
pub type Result<T> = std::result::Result<T, Error>;

pub fn validate_key(key: &str) -> Result<()> {
    if !(1..=48).contains(&key.len())
        || !key
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b == b'-' || b == b'_')
    {
        return Err(Error::Invalid);
    }
    Ok(())
}

#[derive(Debug, Clone, Serialize, Deserialize, Eq, PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Line {
    pub sku: String,
    pub qty: i64,
}
impl Line {
    pub fn check(&self) -> Result<()> {
        validate_key(&self.sku)?;
        if !(1..=1_000_000).contains(&self.qty) {
            return Err(Error::Invalid);
        }
        Ok(())
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Hold {
    pub id: String,
    pub ttl: i64,
    pub lines: Vec<Line>,
}
impl Hold {
    pub fn check(&self) -> Result<()> {
        validate_key(&self.id)?;
        if !(1..=86400).contains(&self.ttl) || !(1..=32).contains(&self.lines.len()) {
            return Err(Error::Invalid);
        }
        let mut keys = BTreeSet::new();
        for l in &self.lines {
            l.check()?;
            if !keys.insert(&l.sku) {
                return Err(Error::Invalid);
            }
        }
        Ok(())
    }
}
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Status {
    Held,
    Confirmed,
    Cancelled,
    Expired,
}
#[derive(Debug, Clone, Copy, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Action {
    Confirm,
    Cancel,
    Expire,
}
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Order {
    pub request: Hold,
    pub expires: i64,
    pub status: Status,
}
impl Order {
    /// 回傳相同狀態表示重送，呼叫端不得再記帳。
    pub fn next(&self, action: Action, now: i64) -> Result<Status> {
        use Action::*;
        use Status::*;
        match (self.status, action) {
            (Held, Expire) if now >= self.expires => Ok(Expired),
            (Held, Confirm) if now < self.expires => Ok(Confirmed),
            (Held, Cancel) if now < self.expires => Ok(Cancelled),
            (Confirmed, Confirm) | (Cancelled, Cancel) | (Expired, Expire) => Ok(self.status),
            _ => Err(Error::Conflict),
        }
    }
}
#[derive(Debug, Serialize, Deserialize)]
pub struct Inventory {
    pub sku: String,
    pub available: i64,
    pub held: i64,
    pub sold: i64,
}
#[derive(Debug, Serialize)]
pub struct Movement {
    pub seq: i64,
    pub reference: String,
    pub kind: String,
    pub sku: String,
    pub available: i64,
    pub held: i64,
    pub sold: i64,
    pub at: i64,
}
