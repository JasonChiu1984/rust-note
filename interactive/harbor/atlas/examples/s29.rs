use std::collections::HashMap;
fn main() {
    let stock = HashMap::from([(String::from("A"), 0)]);
    let present = stock.contains_key("A");
    println!("{}", u8::from(present));
}
