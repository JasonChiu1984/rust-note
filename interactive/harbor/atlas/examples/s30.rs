use std::collections::HashMap;
fn main() {
    let stock = HashMap::from([("A", 0)]);
    for key in ["A", "B"] {
        match stock.get(key) {
            Some(n) => println!("{n}"),
            None => println!("missing"),
        }
    }
}
