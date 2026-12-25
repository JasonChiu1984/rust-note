fn main() {
    let sku = "A12";
    let matched = sku.starts_with('A');
    println!("{}", u8::from(matched));
}
