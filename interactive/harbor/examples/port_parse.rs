use harbor::domain::{Line, validate_key};
use std::io::{self, BufRead};
fn parse(row: &str) -> Result<Line, &'static str> {
    let (sku, digits) = row.split_once(',').ok_or("shape")?;
    if digits.contains(',') {
        return Err("shape");
    }
    validate_key(sku).map_err(|_| "sku")?;
    if !(1..=7).contains(&digits.len())
        || digits.starts_with('0')
        || !digits.bytes().all(|n| n.is_ascii_digit())
    {
        return Err("qty");
    }
    let qty = digits.parse().map_err(|_| "qty")?;
    let item = Line {
        sku: sku.to_owned(),
        qty,
    };
    item.check().map_err(|_| "qty")?;
    Ok(item)
}
fn main() -> io::Result<()> {
    for row in io::stdin().lock().lines() {
        match parse(&row?) {
            Ok(item) => println!("OK {} {}", item.sku, item.qty),
            Err(e) => println!("ERR {e}"),
        }
    }
    Ok(())
}
