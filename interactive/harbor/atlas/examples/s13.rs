fn main() {
    let s = "41";
    match s.parse::<i64>() {
        Ok(n) => println!("{}", n + 1),
        Err(_) => println!("invalid"),
    }
}
