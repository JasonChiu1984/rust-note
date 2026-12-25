use std::io::{self, BufRead};
fn reserve(stock: &mut [u32; 2], demand: [u32; 2]) -> bool {
    let mut draft = *stock;
    for (left, qty) in draft.iter_mut().zip(demand) {
        if qty == 0 || qty > *left {
            return false;
        }
        *left -= qty;
    }
    *stock = draft;
    true
}
fn main() -> io::Result<()> {
    for row in io::stdin().lock().lines() {
        let row = row?;
        let (a, b) = row.split_once(' ').expect("two fixture quantities");
        let demand = [a.parse().unwrap(), b.parse().unwrap()];
        let mut stock = [10, 5];
        let result = if reserve(&mut stock, demand) {
            "OK"
        } else {
            "NO"
        };
        println!("{result} {} {}", stock[0], stock[1]);
    }
    Ok(())
}
