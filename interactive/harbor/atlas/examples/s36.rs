struct Item {
    qty: i32,
}
impl Item {
    fn doubled(&self) -> i32 {
        self.qty * 2
    }
}
fn main() {
    let item = Item { qty: 3 };
    println!("{}", item.doubled());
}
