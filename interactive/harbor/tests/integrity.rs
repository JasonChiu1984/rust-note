use harbor::{
    Store,
    domain::{Action, Error, Hold, Line},
};
use rusqlite::Connection;
use std::path::Path;

fn line(sku: &str, qty: i64) -> Line {
    Line {
        sku: sku.to_owned(),
        qty,
    }
}
fn two() -> Hold {
    Hold {
        id: "o".into(),
        lines: vec![line("A", 3), line("B", 1)],
        ttl: 10,
    }
}
fn stocked(path: &Path) -> Store {
    let db = Store::with_clock(path, || 100).unwrap();
    db.receive("a", &line("A", 10)).unwrap();
    db.receive("b", &line("B", 5)).unwrap();
    db
}
#[test]
fn rows_and_commits() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("data.db");
    let db = stocked(&path);
    db.hold(two()).unwrap();
    db.hold(two()).unwrap();
    db.change("o", Action::Confirm).unwrap();
    assert_eq!(db.snapshot(3).unwrap()[0].held, 3);
    for (asked, end, held, sold) in [
        (0, 0, 0, 0),
        (3, 2, 0, 0),
        (4, 4, 3, 0),
        (5, 4, 3, 0),
        (9, 6, 0, 3),
    ] {
        let cut = db.committed(asked).unwrap();
        assert_eq!(cut.through, end);
        if asked == 0 {
            assert!(cut.stock.is_empty());
            continue;
        }
        assert_eq!((cut.stock[0].held, cut.stock[0].sold), (held, sold));
    }
    assert!(db.discrepancies().unwrap().is_empty());
    assert!(db.committed(-1).is_err());
}
#[test]
fn sweep_is_one_transaction() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("data.db");
    let db = stocked(&path);
    for id in ["o", "p"] {
        db.hold(Hold {
            id: id.into(),
            ..two()
        })
        .unwrap();
    }
    let db = Store::with_clock(&path, || 110).unwrap();
    assert_eq!(db.sweep().unwrap(), 2);
    assert_eq!(db.committed(9).unwrap().through, 6);
    assert_eq!(db.committed(10).unwrap().stock[0].available, 10);
    assert!(db.discrepancies().unwrap().is_empty());
}
#[test]
fn boundary_insert_failure_rolls_back() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("data.db");
    let db = stocked(&path);
    let c = Connection::open(&path).unwrap();
    c.execute_batch(
        "CREATE TRIGGER fail BEFORE INSERT ON commit_ends
        BEGIN SELECT RAISE(ABORT,'simulated failure'); END;",
    )
    .unwrap();
    assert!(matches!(db.hold(two()), Err(Error::Storage(_))));
    assert_eq!(db.stock("A").unwrap().available, 10);
    assert_eq!(db.events(0).unwrap().len(), 2);
    assert!(matches!(db.order("o"), Err(Error::Missing)));
    assert_eq!(db.committed(99).unwrap().through, 2);
    c.execute_batch("DROP TRIGGER fail").unwrap();
    db.hold(two()).unwrap();
    assert_eq!(db.committed(99).unwrap().through, 4);
    assert!(db.discrepancies().unwrap().is_empty());
}
fn legacy(path: &Path) -> Connection {
    let c = Connection::open(path).unwrap();
    c.execute_batch(include_str!("../src/schema.sql")).unwrap();
    for sku in ["A", "B"] {
        c.execute("INSERT INTO stock VALUES(?,10,0,0)", [sku])
            .unwrap();
        c.execute("INSERT INTO receipts VALUES(?1,?1,10)", [sku])
            .unwrap();
        c.execute(
            "INSERT INTO ledger(reference,kind,sku,da,dh,ds,at)
            VALUES(?1,'receive',?1,10,0,0,80)",
            [sku],
        )
        .unwrap();
    }
    c
}
#[test]
fn explicit_upgrade_preserves_old_head() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("data.db");
    assert!(Store::upgrade(&path).is_err());
    drop(legacy(&path));
    assert!(matches!(Store::open(&path), Err(Error::Upgrade)));
    let db = Store::upgrade(&path).unwrap();
    assert!(db.committed(0).unwrap().stock.is_empty());
    assert!(matches!(db.committed(1), Err(Error::UnknownBoundary)));
    assert_eq!(db.snapshot(1).unwrap().len(), 1);
    assert_eq!(db.committed(2).unwrap().stock.len(), 2);
    db.hold(two()).unwrap();
    let again = Store::upgrade(&path).unwrap();
    assert_eq!(again.committed(3).unwrap().through, 2);
    assert!(again.discrepancies().unwrap().is_empty());
}
#[test]
fn migration_failure_keeps_v1() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("data.db");
    let c = legacy(&path);
    c.execute_batch("CREATE INDEX one_baseline ON stock(held)")
        .unwrap();
    assert!(Store::upgrade(&path).is_err());
    let version: i64 = c
        .pragma_query_value(None, "user_version", |r| r.get(0))
        .unwrap();
    assert_eq!(version, 1);
    assert!(c.prepare("SELECT * FROM commit_ends").is_err());
    c.execute_batch("DROP INDEX one_baseline").unwrap();
    assert_eq!(
        Store::upgrade(&path).unwrap().stock("B").unwrap().available,
        10
    );
}
#[test]
fn audit_compares_documents_too() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("data.db");
    let db = stocked(&path);
    db.hold(two()).unwrap();
    db.change("o", Action::Cancel).unwrap();
    assert!(db.discrepancies().unwrap().is_empty());
    let c = Connection::open(path).unwrap();
    c.execute("UPDATE receipts SET qty=11 WHERE id='a'", [])
        .unwrap();
    assert_eq!(db.discrepancies().unwrap(), vec!["A"]);
    c.execute("UPDATE orders SET status='confirmed'", [])
        .unwrap();
    assert_eq!(db.discrepancies().unwrap(), vec!["A", "B"]);
}
#[test]
fn mixed_payload_race() {
    use std::sync::{Arc, Barrier};
    let dir = tempfile::tempdir().unwrap();
    let db = stocked(&dir.path().join("data.db"));
    let ready = Arc::new(Barrier::new(8));
    let jobs: Vec<_> = (0..8)
        .map(|i| {
            let db = db.clone();
            let ready = ready.clone();
            std::thread::spawn(move || {
                let mut req = two();
                req.lines[0].qty = 1 + i % 2;
                ready.wait();
                db.hold(req)
            })
        })
        .collect();
    let mut accepted = 0;
    for job in jobs {
        match job.join().unwrap() {
            Ok(_) => accepted += 1,
            Err(Error::Reused) => {}
            other => panic!("{other:?}"),
        }
    }
    assert_eq!(accepted, 4);
    assert_eq!(db.events(0).unwrap().len(), 4);
    assert!(db.discrepancies().unwrap().is_empty());
}

#[test]
fn reader_blocks_commit_then_retry_succeeds() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("locked.db");
    let db = stocked(&path);
    // DELETE 模式允許 RESERVED 與 SHARED 並存。提交需要 EXCLUSIVE。
    let reader = Connection::open(&path).unwrap();
    reader
        .execute_batch("PRAGMA journal_mode=DELETE; BEGIN; SELECT * FROM stock;")
        .unwrap();
    let failed = db.hold(two());
    assert!(
        matches!(failed,Err(Error::Storage(rusqlite::Error::SqliteFailure(e,_)))
        if e.code==rusqlite::ErrorCode::DatabaseBusy)
    );
    reader.execute_batch("ROLLBACK").unwrap();
    assert_eq!(db.stock("A").unwrap().available, 10);
    assert_eq!(db.committed(99).unwrap().through, 2);
    assert_eq!(db.events(0).unwrap().len(), 2);
    assert!(matches!(db.order("o"), Err(Error::Missing)));
    db.hold(two()).unwrap();
    assert_eq!(db.committed(99).unwrap().through, 4);
    assert!(db.discrepancies().unwrap().is_empty());
}

#[test]
fn restore_v1_after_trial_upgrade() {
    let dir = tempfile::tempdir().unwrap();
    let original = dir.path().join("original.db");
    let backup = dir.path().join("backup.db");
    let trial = dir.path().join("trial.db");
    let restored = dir.path().join("restored.db");
    // VACUUM INTO 產生一致的獨立檔案。演練只使用暫存目錄和全新路徑。
    let source = legacy(&original);
    source
        .execute("VACUUM INTO ?1", [backup.to_str().unwrap()])
        .unwrap();
    drop(source);
    std::fs::copy(&backup, &trial).unwrap();
    let db = Store::upgrade(&trial).unwrap();
    assert!(db.discrepancies().unwrap().is_empty());
    let report = db.committed(2).unwrap();
    assert_eq!(report.through, 2);
    assert_eq!(report.stock.len(), 2);
    for (row, sku) in report.stock.iter().zip(["A", "B"]) {
        assert_eq!(row.sku, sku);
        assert_eq!((row.available, row.held, row.sold), (10, 0, 0));
    }
    std::fs::copy(&backup, &restored).unwrap();
    for (path, version) in [(&original, 1), (&backup, 1), (&trial, 2), (&restored, 1)] {
        let c = Connection::open(path).unwrap();
        let v: i64 = c
            .pragma_query_value(None, "user_version", |r| r.get(0))
            .unwrap();
        assert_eq!(v, version);
        let result: String = c
            .query_row("PRAGMA integrity_check", [], |r| r.get(0))
            .unwrap();
        assert_eq!(result, "ok");
        assert!(
            !c.prepare("PRAGMA foreign_key_check")
                .unwrap()
                .exists([])
                .unwrap()
        );
        let count: i64 = c.query_row("SELECT COUNT(*) FROM stock WHERE available=10 AND held=0 AND sold=0 AND sku IN ('A','B')", [], |r| r.get(0)).unwrap();
        assert_eq!(count, 2);
        let last: i64 = c
            .query_row("SELECT MAX(seq) FROM ledger", [], |r| r.get(0))
            .unwrap();
        assert_eq!(last, 2);
    }
}
