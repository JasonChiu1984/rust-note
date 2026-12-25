use std::collections::HashSet;
fn main() {
    let xs = ["A", "B", "A"];
    let unique: HashSet<_> = xs.into_iter().collect();
    println!("{}", unique.len());
}
