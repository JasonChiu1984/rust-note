fn next_id(raw: &str) -> Result<i64, std::num::ParseIntError> {
    let value = raw.parse::<i32>()?;
    Ok(i64::from(value) + 1)
}
fn main() {
    for raw in ["7", "x"] {
        match next_id(raw) {
            Ok(value) => println!("{value}"),
            Err(_) => println!("invalid"),
        }
    }
}
