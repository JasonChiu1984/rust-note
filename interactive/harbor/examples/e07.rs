use std::collections::BTreeMap;
fn main() {
    let rows = [("A", 3), ("B", 2), ("A", 4), ("C", 0)];
    let mut totals = BTreeMap::new();
    for &(sku, n) in rows.iter().filter(|(_, n)| *n > 0) {
        *totals.entry(sku).or_insert(0) += n;
    }
    let units: i32 = totals.values().sum();
    assert_eq!(units, 9);
    let pick: Vec<_> = totals.into_iter().filter(|(_, n)| *n >= 3).collect();
    assert_eq!(pick, [("A", 7)]);
    println!("{pick:?}");
}
