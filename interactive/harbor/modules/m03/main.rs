use rusqlite::Connection;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let n: i64 = std::env::args().nth(1).ok_or("missing")?.parse()?;
    let db = Connection::open_in_memory()?;
    db.pragma_update(None, "foreign_keys", true)?;
    db.execute_batch(include_str!("../../src/schema.sql"))?;
    match db.execute("INSERT INTO stock VALUES('A',?,2,1)", [n]) {
        Ok(_) => println!("accept"),
        Err(rusqlite::Error::SqliteFailure(e, _))
            if e.extended_code == rusqlite::ffi::SQLITE_CONSTRAINT_CHECK =>
        {
            println!("reject")
        }
        Err(e) => return Err(e.into()),
    }
    Ok(())
}
