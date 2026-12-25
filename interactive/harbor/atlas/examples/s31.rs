use std::collections::HashMap;
fn main() {
    let mut counts = HashMap::new();
    for key in ["A", "B", "A"] {
        *counts.entry(key).or_insert(0) += 1;
    }
    println!("{}", counts["A"]);
}
