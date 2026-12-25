fn quote(known: bool) -> Option<i32> {
    known.then_some(0)
}
fn main() {
    for known in [true, false] {
        match quote(known) {
            Some(price) => println!("{price}"),
            None => println!("none"),
        }
    }
}
