use harbor::{
    Store,
    domain::{Action::*, Status::*, *},
};
use std::sync::{Arc, Barrier};
fn line(sku: &str, qty: i64) -> Line {
    Line {
        sku: sku.into(),
        qty,
    }
}
fn request(id: &str, qty: i64) -> Hold {
    Hold {
        id: id.into(),
        ttl: 60,
        lines: vec![line("A", qty)],
    }
}
fn setup() -> (tempfile::TempDir, Store) {
    let dir = tempfile::tempdir().unwrap();
    let db = Store::with_clock(dir.path().join("test.db"), || 100).unwrap();
    db.receive("r", &line("A", 10)).unwrap();
    (dir, db)
}
#[test]
fn input_boundaries() {
    for key in ["", "a b", "中文", &"x".repeat(49)] {
        assert!(validate_key(key).is_err())
    }
    assert!(validate_key(&"x".repeat(48)).is_ok());
    for n in [0, -1, 1_000_001] {
        assert!(line("A", n).check().is_err())
    }
    let mut r = request("o", 1);
    r.lines.push(line("A", 2));
    assert!(r.check().is_err());
    r.lines.clear();
    assert!(r.check().is_err());
    r.lines = (0..33).map(|i| line(&i.to_string(), 1)).collect();
    assert!(r.check().is_err());
    r.lines.pop();
    r.ttl = 86400;
    assert!(r.check().is_ok());
    r.ttl += 1;
    assert!(r.check().is_err());
}
#[test]
fn receipt_retry() {
    let (_d, s) = setup();
    assert_eq!(s.receive("r", &line("A", 10)).unwrap().available, 10);
    assert!(matches!(s.receive("r", &line("A", 11)), Err(Error::Reused)));
    assert_eq!(s.events(0).unwrap().len(), 1);
}
#[test]
fn rollback_all_lines() {
    let (_d, s) = setup();
    let mut r = request("o", 4);
    r.lines.push(line("B", 1));
    assert!(matches!(s.hold(r), Err(Error::Shortage)));
    assert_eq!(s.stock("A").unwrap().available, 10);
    assert!(matches!(s.order("o"), Err(Error::Missing)));
    assert_eq!(s.events(0).unwrap().len(), 1);
}
#[test]
fn canonical_retry_and_confirmation() {
    let (_d, s) = setup();
    s.receive("b", &line("B", 8)).unwrap();
    let mut r = request("o", 2);
    r.lines.push(line("B", 5));
    s.hold(r.clone()).unwrap();
    r.lines.reverse();
    assert_eq!(s.hold(r.clone()).unwrap().expires, 160);
    for _ in 0..2 {
        assert_eq!(s.change("o", Confirm).unwrap().status, Confirmed)
    }
    assert_eq!(s.hold(r.clone()).unwrap().status, Confirmed);
    r.ttl = 50;
    assert!(matches!(s.hold(r), Err(Error::Reused)));
    assert!(s.change("o", Cancel).is_err());
    let a = s.stock("A").unwrap();
    assert_eq!((a.available, a.held, a.sold), (8, 0, 2));
    assert_eq!(s.stock("B").unwrap().sold, 5);
    assert_eq!(s.events(0).unwrap().len(), 6);
    assert!(s.discrepancies().unwrap().is_empty());
}
#[test]
fn cancel_twice() {
    let (_d, s) = setup();
    s.hold(request("o", 10)).unwrap();
    for _ in 0..2 {
        s.change("o", Cancel).unwrap();
    }
    assert_eq!(s.stock("A").unwrap().available, 10);
    assert!(s.change("o", Confirm).is_err());
    assert_eq!(s.events(0).unwrap().len(), 3);
}
#[test]
fn deadline_after_restart() {
    let (dir, s) = setup();
    s.hold(request("o", 7)).unwrap();
    assert!(s.change("o", Expire).is_err());
    assert_eq!(s.sweep().unwrap(), 0);
    drop(s);
    let db = Store::with_clock(dir.path().join("test.db"), || 160).unwrap();
    for act in [Confirm, Cancel] {
        assert!(matches!(db.change("o", act), Err(Error::Conflict)));
    }
    assert_eq!(db.sweep().unwrap(), 1);
    assert_eq!(db.sweep().unwrap(), 0);
    assert_eq!(db.order("o").unwrap().status, Expired);
    assert_eq!(db.stock("A").unwrap().available, 10);
}
#[test]
fn race_for_last_units() {
    let (_d, s) = setup();
    let barrier = Arc::new(Barrier::new(8));
    let jobs: Vec<_> = (0..8)
        .map(|i| {
            let b = barrier.clone();
            let db = s.clone();
            std::thread::spawn(move || {
                b.wait();
                db.hold(request(&format!("o{i}"), 3))
            })
        })
        .collect();
    let mut wins = 0;
    for j in jobs {
        match j.join().unwrap() {
            Ok(_) => wins += 1,
            Err(Error::Shortage) => {}
            e => panic!("{e:?}"),
        }
    }
    assert_eq!(wins, 3);
    assert_eq!(s.stock("A").unwrap().available, 1);
    assert!(s.discrepancies().unwrap().is_empty());
}
#[test]
fn two_pages_and_two_batches() {
    let (dir, s) = setup();
    s.receive("more", &line("A", 50)).unwrap();
    for i in 0..51 {
        s.hold(request(&format!("o{i}"), 1)).unwrap();
    }
    let db = Store::with_clock(dir.path().join("test.db"), || 161).unwrap();
    assert_eq!(db.sweep().unwrap(), 50);
    assert_eq!(db.sweep().unwrap(), 1);
    let first = db.events(0).unwrap();
    assert_eq!(first.len(), 100);
    let second = db.events(first.last().unwrap().seq).unwrap();
    assert_eq!(second.len(), 4);
    assert_eq!(second[0].seq, 101);
    assert!(db.discrepancies().unwrap().is_empty());
}
#[test]
fn audit_detects_drift() {
    let (dir, s) = setup();
    rusqlite::Connection::open(dir.path().join("test.db"))
        .unwrap()
        .execute("UPDATE stock SET available=9", [])
        .unwrap();
    assert_eq!(s.discrepancies().unwrap(), vec!["A"]);
}
#[test]
fn same_id_race() {
    let (_d, s) = setup();
    let barrier = Arc::new(Barrier::new(8));
    let jobs: Vec<_> = (0..8)
        .map(|_| {
            let b = barrier.clone();
            let db = s.clone();
            std::thread::spawn(move || {
                b.wait();
                db.hold(request("same", 3))
            })
        })
        .collect();
    for job in jobs {
        let o = job.join().unwrap().unwrap();
        assert_eq!((o.status, o.expires), (Held, 160));
    }
    assert_eq!(s.stock("A").unwrap().available, 7);
    assert_eq!(s.events(0).unwrap().len(), 2);
}
#[test]
fn ledger_guards_and_orphans() {
    let (dir, s) = setup();
    let c = rusqlite::Connection::open(dir.path().join("test.db")).unwrap();
    assert!(c.execute("DELETE FROM ledger", []).is_err());
    assert!(c.execute("UPDATE ledger SET da=7", []).is_err());
    // 模擬外部工具略過外鍵檢查，遺失庫存主檔。
    c.pragma_update(None, "foreign_keys", false).unwrap();
    c.execute("DELETE FROM stock", []).unwrap();
    assert_eq!(s.discrepancies().unwrap(), vec!["A"]);
}
#[test]
fn reject_foreign_file_and_bad_order() {
    let (dir, s) = setup();
    let path = dir.path().join("test.db");
    s.hold(request("o", 1)).unwrap();
    let c = rusqlite::Connection::open(&path).unwrap();
    c.execute(
        "UPDATE orders SET request=json_set(request,'$.id','other')",
        [],
    )
    .unwrap();
    assert!(matches!(s.change("o", Confirm), Err(Error::Internal)));
    assert_eq!(s.stock("A").unwrap().held, 1);
    c.pragma_update(None, "application_id", 99).unwrap();
    assert!(Store::open(&path).is_err());
}

#[test]
fn retry_after_time_and_stock_changed() {
    let (dir, db) = setup();
    let path = dir.path().join("test.db");
    let req = request("o", 3);
    assert_eq!(db.hold(req.clone()).unwrap().expires, 160);
    let later = Store::with_clock(&path, || 130).unwrap();
    assert_eq!(later.hold(req).unwrap().expires, 160);
    assert_eq!(later.order("o").unwrap().expires, 160);
    let a = later.receive("r", &line("A", 10)).unwrap();
    assert_eq!((a.available, a.held, a.sold), (7, 3, 0));
    assert_eq!(later.events(0).unwrap().len(), 2);
    let end = Store::with_clock(&path, || 160).unwrap();
    assert_eq!(end.sweep().unwrap(), 1);
    assert_eq!(end.change("o", Expire).unwrap().status, Expired);
    let a = end.stock("A").unwrap();
    assert_eq!((a.available, a.held, a.sold), (10, 0, 0));
    assert_eq!(end.events(0).unwrap().len(), 3);
    assert!(end.discrepancies().unwrap().is_empty());
}

#[test]
fn held_and_sold_both_count_toward_capacity() {
    let dir = tempfile::tempdir().unwrap();
    let db = Store::with_clock(dir.path().join("limit.db"), || 100).unwrap();
    let million = line("A", 1_000_000);
    for i in 0..1000 {
        db.receive(&format!("r{i}"), &million).unwrap();
    }
    db.hold(request("paid", 1)).unwrap();
    db.change("paid", Confirm).unwrap();
    db.hold(request("pending", 1)).unwrap();
    let before = db.committed(i64::MAX).unwrap().through;
    assert_eq!(before, 1003);
    assert!(matches!(
        db.receive("extra", &line("A", 1)),
        Err(Error::Capacity)
    ));
    let a = db.receive("r0", &million).unwrap();
    assert_eq!((a.available, a.held, a.sold), (999_999_998, 1, 1));
    assert!(db.events(before).unwrap().is_empty());
    assert!(db.discrepancies().unwrap().is_empty());
}
