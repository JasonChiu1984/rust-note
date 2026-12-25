fn label(mut name: String) -> String {
    name.push_str("-01");
    name
}
fn main() {
    let raw = String::from("TEA");
    let count = 3_u32;
    let saved = count;
    let sku = label(raw);
    assert_eq!(saved, count);
    assert_eq!(sku, "TEA-01");
    println!("{sku} × {count}");
}
