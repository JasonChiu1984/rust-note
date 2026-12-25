use harbor::{
    Store,
    domain::{Error, Hold, Line},
};
fn line(sku: &str, qty: i64) -> Line {
    Line {
        sku: sku.into(),
        qty,
    }
}
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1);
    let input = args.next().ok_or("expected 1..9")?;
    let qty: i64 = input.parse()?;
    if args.next().is_some() || input.len() != 1 || !(1..=9).contains(&qty) {
        return Err("expected one digit 1..9".into());
    }
    let dir = tempfile::tempdir()?;
    let db = Store::with_clock(dir.path().join("demo.db"), || 100)?;
    db.receive("r1", &line("A", 5))?;
    db.receive("r2", &line("B", 4))?;
    let request = Hold {
        id: "o".into(),
        ttl: 60,
        lines: vec![line("A", 3), line("B", qty)],
    };
    let state = match db.hold(request) {
        Ok(_) => "held",
        Err(Error::Shortage) => "shortage",
        Err(e) => return Err(e.into()),
    };
    let a = db.stock("A")?.available;
    let b = db.stock("B")?.available;
    println!("{state} {a} {b}");
    Ok(())
}
