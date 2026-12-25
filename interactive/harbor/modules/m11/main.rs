use rusqlite::Connection;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let n: i64 = std::env::args().nth(1).ok_or("missing")?.parse()?;
    let mut db = Connection::open_in_memory()?;
    db.pragma_update(None, "foreign_keys", true)?;
    db.execute_batch(include_str!("../../src/schema.sql"))?;
    if n > 0 {
        db.execute("INSERT INTO stock VALUES('A',10,0,0)", [])?;
        db.execute("INSERT INTO receipts VALUES('r','A',10)", [])?;
        db.execute(
            "INSERT INTO ledger VALUES(?,'r','receive','A',10,0,0,100)",
            [n],
        )?;
    }
    let tx = db.transaction_with_behavior(rusqlite::TransactionBehavior::Immediate)?;
    tx.execute_batch(include_str!("../../src/v2.sql"))?;
    tx.commit()?;
    let sql = "SELECT COALESCE(MAX(seq),0) FROM commit_ends WHERE baseline=1";
    let baseline: i64 = db.query_row(sql, [], |r| r.get(0))?;
    println!("{baseline}");
    Ok(())
}
