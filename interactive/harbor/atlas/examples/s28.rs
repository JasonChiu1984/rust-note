use std::collections::HashMap;
fn main() {
    let mut stock = HashMap::<String, i32>::new();
    stock.insert("A".to_owned(), 3);
    stock.insert("B".to_owned(), 2);
    stock.insert("A".to_owned(), 7);
    println!("{} {}", stock.len(), stock["A"]);
}
