#[derive(Debug)]
struct Tag<'a> {
    zone: &'a str,
    sku: &'a str,
}
fn decode(raw: &str) -> Option<Tag<'_>> {
    let (zone, sku) = raw.split_once('/')?;
    if zone.is_empty() || sku.is_empty() {
        return None;
    }
    Some(Tag { zone, sku })
}
fn main() {
    let raw = String::from("北區/TEA");
    let t = decode(&raw).unwrap();
    assert!(decode("/TEA").is_none());
    assert_eq!(decode("北區/A/B").unwrap().sku, "A/B");
    assert!(decode("A/").is_none());
    assert!(decode("A").is_none());
    println!("{} → {}", t.zone, t.sku);
}
