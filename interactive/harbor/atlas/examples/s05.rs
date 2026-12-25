fn main() {
    let (mut a, mut b) = (2, 5);
    std::mem::swap(&mut a, &mut b);
    println!("{a} {b}");
}
