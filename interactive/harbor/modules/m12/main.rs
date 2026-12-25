use rusqlite::Connection;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let n: i64 = std::env::args().nth(1).ok_or("missing")?.parse()?;
    let db = Connection::open_in_memory()?;
    db.pragma_update(None, "foreign_keys", true)?;
    db.execute_batch(include_str!("../../src/schema.sql"))?;
    db.execute("INSERT INTO stock VALUES('A',10,0,0)", [])?;
    db.execute("INSERT INTO receipts VALUES('r','A',?)", [n])?;
    db.execute(
        "INSERT INTO ledger VALUES(1,'r','receive','A',10,0,0,100)",
        [],
    )?;
    let mut stmt = db.prepare(include_str!("../../src/audit.sql"))?;
    let rows = stmt.query_map([], |row| row.get::<_, String>(0))?;
    let keys = rows.collect::<rusqlite::Result<Vec<_>>>()?;
    if keys.is_empty() {
        println!("balanced");
    } else {
        println!("{}", keys.join(","));
    }
    Ok(())
}
