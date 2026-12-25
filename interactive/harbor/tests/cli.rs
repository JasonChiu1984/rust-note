use harbor::{Store, domain::Line};
use std::process::Command;
#[test]
fn snapshot_and_audit() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("cli.db");
    let run = |args: &[&str]| {
        Command::new(env!("CARGO_BIN_EXE_harbor"))
            .env("HARBOR_DB", &path)
            .args(args)
            .output()
            .unwrap()
    };
    assert!(!run(&["audit"]).status.success());
    assert!(!path.exists());
    let db = Store::open(&path).unwrap();
    for i in 1..=105 {
        db.receive(
            &format!("r{i}"),
            &Line {
                sku: "A".into(),
                qty: 2,
            },
        )
        .unwrap();
    }
    assert!(db.snapshot(0).unwrap().is_empty());
    assert!(db.snapshot(-1).is_err());
    assert_eq!(db.snapshot(76).unwrap()[0].available, 152);
    assert_eq!(db.snapshot(200).unwrap()[0].available, 210);
    let out = run(&["snapshot", "102"]);
    assert!(out.status.success());
    let rows: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    assert_eq!(rows[0]["available"], 204);
    let committed = run(&["committed", "102"]);
    assert!(committed.status.success());
    let report: serde_json::Value = serde_json::from_slice(&committed.stdout).unwrap();
    assert_eq!(report["through"], 102);
    assert_eq!(report["stock"], rows);
    assert!(run(&["upgrade"]).status.success());
    assert!(run(&["audit"]).status.success());
    assert!(run(&["sweep"]).status.success());
    assert!(!run(&["snapshot", "oops"]).status.success());
}
#[test]
fn maintenance_never_initializes_empty_files() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("empty.db");
    std::fs::write(&path, []).unwrap();
    for args in ["audit", "sweep", "snapshot 0", "committed 0", "upgrade"] {
        let out = Command::new(env!("CARGO_BIN_EXE_harbor"))
            .env("HARBOR_DB", &path)
            .args(args.split_whitespace())
            .output()
            .unwrap();
        assert!(!out.status.success(), "{args}");
        assert_eq!(std::fs::metadata(&path).unwrap().len(), 0);
    }
}

#[cfg(unix)]
#[test]
fn non_utf8_db_never_falls_back() {
    use std::{ffi::OsStr, os::unix::ffi::OsStrExt};
    let dir = tempfile::tempdir().unwrap();
    Store::open(dir.path().join("harbor.db")).unwrap();
    let missing = dir.path().join(OsStr::from_bytes(b"missing-\xff.db"));
    let run = || {
        Command::new(env!("CARGO_BIN_EXE_harbor"))
            .current_dir(dir.path())
            .env("HARBOR_DB", &missing)
            .arg("audit")
            .output()
            .unwrap()
    };
    let result = run();
    assert!(!result.status.success());
    assert!(String::from_utf8_lossy(&result.stderr).contains("database not found"));
    assert!(!missing.exists());
    Store::open(&missing).unwrap();
    assert!(run().status.success());
}
