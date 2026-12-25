fn main() {
    let free = false;
    let fee = if free { 0 } else { 80 };
    println!("{fee}");
}
