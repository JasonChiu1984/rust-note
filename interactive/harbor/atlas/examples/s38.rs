fn identity<T>(value: T) -> T {
    value
}
fn main() {
    let number = identity(7);
    let code = identity(String::from("A"));
    println!("{number} {code}");
}
