use harbor::{
    Store,
    domain::{Error, Hold, Line},
};
fn line(qty: i64) -> Line {
    Line {
        sku: "A".into(),
        qty,
    }
}
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1);
    let token = args.next().ok_or("expected rN or nN")?;
    if args.next().is_some() || token.len() != 2 || !token.is_ascii() {
        return Err("expected rN or nN".into());
    }
    let (key, digit) = token.split_at(1);
    if !matches!(key, "r" | "n") {
        return Err("expected r or n".into());
    }
    let qty: i64 = digit.parse()?;
    let dir = tempfile::tempdir()?;
    let db = Store::with_clock(dir.path().join("demo.db"), || 100)?;
    db.receive("r", &line(5))?;
    db.hold(Hold {
        id: "o".into(),
        ttl: 60,
        lines: vec![line(3)],
    })?;
    let state = match db.receive(key, &line(qty)) {
        Ok(_) => "ok",
        Err(Error::Reused) => "reused",
        Err(Error::Invalid) => "invalid",
        Err(e) => return Err(e.into()),
    };
    let available = db.stock("A")?.available;
    let count = db.events(0)?.len();
    println!("{state} {available} {count}");
    Ok(())
}
