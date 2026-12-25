use harbor::{
    Store,
    domain::{Action, Hold, Inventory, Line},
};
fn line(sku: &str, qty: i64) -> Line {
    Line {
        sku: sku.into(),
        qty,
    }
}
fn held(stock: &[Inventory]) -> i64 {
    stock.iter().map(|row| row.held).sum()
}
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1);
    let token = args.next().ok_or("expected one digit 0..9")?;
    if args.next().is_some() || token.len() != 1 {
        return Err("expected one digit 0..9".into());
    }
    let requested: i64 = token.parse()?;
    let dir = tempfile::tempdir()?;
    let db = Store::with_clock(dir.path().join("demo.db"), || 100)?;
    db.receive("a", &line("A", 10))?;
    db.receive("b", &line("B", 5))?;
    db.hold(Hold {
        id: "o".into(),
        ttl: 60,
        lines: vec![line("A", 3), line("B", 1)],
    })?;
    db.change("o", Action::Confirm)?;
    let raw = db.snapshot(requested)?;
    let report = db.committed(requested)?;
    println!("{} {} {}", report.through, held(&raw), held(&report.stock));
    Ok(())
}
