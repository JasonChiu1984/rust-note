use harbor::Report;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let n: i64 = std::env::args().nth(1).ok_or("missing")?.parse()?;
    let r = Report {
        requested: n,
        through: n.min(2),
        stock: Vec::new(),
    };
    println!("{} {}", r.requested, r.through);
    Ok(())
}
