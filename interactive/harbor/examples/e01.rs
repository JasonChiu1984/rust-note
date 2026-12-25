fn quote(cents: u32, units: u32) -> Option<u32> {
    let subtotal = cents.checked_mul(units)?;
    let freight = if subtotal >= 1000 { 0 } else { 80 };
    subtotal.checked_add(freight)
}
fn main() {
    let price = "250";
    let price = price.parse::<u32>().expect("fixture is numeric");
    assert_eq!(quote(price, 3), Some(830));
    assert_eq!(quote(u32::MAX, 2), None);
    println!("{:?}", quote(price, 4));
}
