fn main() {
    let xs: Vec<i32> = Vec::from([7, 8]);
    match xs.first() {
        Some(n) => println!("{n}"),
        None => println!("none"),
    }
}
