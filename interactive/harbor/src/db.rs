use crate::domain::{Error, Result};
use rusqlite::{Connection, OpenFlags, Transaction, TransactionBehavior};
use std::{
    path::{Path, PathBuf},
    time::{Duration, SystemTime, UNIX_EPOCH},
};

#[derive(Clone)]
pub struct Store {
    path: PathBuf,
    clock: fn() -> i64,
}
fn unix_seconds() -> i64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(-1, |d| d.as_secs() as i64)
}
#[derive(Clone, Copy, PartialEq)]
enum Mode {
    Serve,
    Existing,
    Upgrade,
}
impl Store {
    /// 維運命令禁止建立新檔，也不初始化既有空檔。
    pub fn existing(path: impl AsRef<Path>) -> Result<Self> {
        Self::init(path.as_ref(), unix_seconds, Mode::Existing)
    }
    pub fn open(path: impl AsRef<Path>) -> Result<Self> {
        Self::with_clock(path, unix_seconds)
    }
    /// 時鐘於取得寫鎖後才取樣。測試可傳入固定時間。
    pub fn with_clock(path: impl AsRef<Path>, clock: fn() -> i64) -> Result<Self> {
        Self::init(path.as_ref(), clock, Mode::Serve)
    }
    /// 明確選擇將舊版升級。只接受現有檔案。
    pub fn upgrade(path: impl AsRef<Path>) -> Result<Self> {
        Self::init(path.as_ref(), unix_seconds, Mode::Upgrade)
    }
    fn init(path: &Path, clock: fn() -> i64, mode: Mode) -> Result<Self> {
        if mode != Mode::Serve && !path.is_file() {
            return Err(Error::Missing);
        }
        if path.as_os_str().is_empty()
            || path == Path::new(":memory:")
            || path.to_string_lossy().starts_with("file:")
        {
            return Err(Error::Invalid);
        }
        let store = Self {
            path: std::path::absolute(path).map_err(|_| Error::Invalid)?,
            clock,
        };
        let mut c = store.connection(mode == Mode::Serve)?;
        let app: i64 = c.pragma_query_value(None, "application_id", |r| r.get(0))?;
        let version: i64 = c.pragma_query_value(None, "user_version", |r| r.get(0))?;
        if (app, version) == (0x48425231, 2) {
            return Ok(store);
        }
        if (app, version) == (0x48425231, 1) && mode != Mode::Upgrade {
            return Err(Error::Upgrade);
        }
        if mode == Mode::Existing {
            return Err(Error::Invalid);
        }
        let tx = c.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let version: i64 = tx.pragma_query_value(None, "user_version", |r| r.get(0))?;
        let app: i64 = tx.pragma_query_value(None, "application_id", |r| r.get(0))?;
        if (app, version) == (0x48425231, 2) {
            tx.commit()?;
            return Ok(store);
        }
        if !matches!(
            (version, app, mode),
            (0, 0, Mode::Serve) | (1, 0x48425231, Mode::Upgrade)
        ) {
            return Err(Error::Internal);
        }
        if version == 0 {
            let n: i64 = tx.query_row(
                "SELECT COUNT(*) FROM sqlite_schema WHERE name NOT GLOB 'sqlite_*'",
                [],
                |r| r.get(0),
            )?;
            if n != 0 {
                return Err(Error::Invalid);
            }
            tx.execute_batch(include_str!("schema.sql"))?;
        }
        tx.execute_batch(include_str!("v2.sql"))?;
        tx.commit()?;
        Ok(store)
    }
    pub(crate) fn connect(&self) -> Result<Connection> {
        self.connection(false)
    }
    fn connection(&self, create: bool) -> Result<Connection> {
        let mut flags = OpenFlags::SQLITE_OPEN_READ_WRITE;
        if create {
            flags |= OpenFlags::SQLITE_OPEN_CREATE
        }
        let c = Connection::open_with_flags(&self.path, flags)?;
        c.busy_timeout(Duration::from_secs(3))?;
        c.pragma_update(None, "foreign_keys", true)?;
        c.pragma_update(None, "recursive_triggers", true)?;
        Ok(c)
    }
    fn last_seq(c: &Connection) -> Result<i64> {
        Ok(c.query_row("SELECT COALESCE(MAX(seq),0) FROM ledger", [], |r| r.get(0))?)
    }
    pub(crate) fn write<T>(
        &self,
        work: impl FnOnce(&Transaction<'_>, i64) -> Result<T>,
    ) -> Result<T> {
        let mut c = self.connect()?;
        let tx = c.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let now = (self.clock)();
        if now < 0 {
            return Err(Error::Internal);
        }
        let before = Self::last_seq(&tx)?;
        let result = work(&tx, now)?;
        let after = Self::last_seq(&tx)?;
        if after > before {
            tx.execute("INSERT INTO commit_ends(seq,baseline) VALUES(?,0)", [after])?;
        }
        tx.commit()?;
        Ok(result)
    }
}
