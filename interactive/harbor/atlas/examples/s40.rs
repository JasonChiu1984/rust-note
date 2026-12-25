fn positive(n: i32) -> Result<i32, &'static str> {
    if n <= 0 {
        return Err("invalid");
    }
    Ok(n)
}
fn main() {
    for n in [3, 0, 2] {
        match positive(n) {
            Ok(value) => println!("{value}"),
            Err(err) => println!("{err}"),
        }
    }
}
