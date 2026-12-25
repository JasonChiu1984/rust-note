struct Item {
    qty: i32,
}
impl Item {
    fn add(&mut self, n: i32) {
        self.qty += n;
    }
}
fn main() {
    let mut item = Item { qty: 3 };
    item.add(2);
    println!("{}", item.qty);
}
