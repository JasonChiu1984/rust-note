struct Item {
    sku: String,
    qty: i32,
}
fn main() {
    let item = Item {
        sku: String::from("A"),
        qty: 3,
    };
    println!("{}={}", item.sku, item.qty);
}
