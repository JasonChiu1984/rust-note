use harbor::{Store, domain::Error, domain::Line};
use rusqlite::Connection;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let n: i64 = std::env::args().nth(1).ok_or("missing")?.parse()?;
    let dir = tempfile::tempdir()?;
    let path = dir.path().join("trial.db");
    let store = Store::with_clock(&path, || 100)?;
    let c = Connection::open(path)?;
    c.execute_batch(
        "CREATE TRIGGER fail_doc BEFORE INSERT ON receipts WHEN NEW.qty>5
         BEGIN SELECT RAISE(ABORT,'lab failure'); END;",
    )?;
    let line = Line {
        sku: "A".into(),
        qty: n,
    };
    match store.receive("r", &line) {
        Err(Error::Storage(rusqlite::Error::SqliteFailure(_, Some(msg))))
            if msg == "lab failure" => {}
        Err(e) => return Err(e.into()),
        Ok(_) => {}
    }
    let stocks: i64 = c.query_row("SELECT COUNT(*) FROM stock", [], |r| r.get(0))?;
    let docs: i64 = c.query_row("SELECT COUNT(*) FROM receipts", [], |r| r.get(0))?;
    println!("{stocks} {docs}");
    Ok(())
}
