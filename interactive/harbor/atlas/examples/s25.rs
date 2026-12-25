fn main() {
    let xs = [-1, 2, 0, 5];
    let positive: Vec<_> = xs.iter().copied().filter(|x| *x > 0).collect();
    let words: Vec<_> = positive.iter().map(i32::to_string).collect();
    println!("{}", words.join(" "));
}
