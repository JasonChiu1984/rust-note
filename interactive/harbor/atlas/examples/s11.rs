fn main() {
    let mut attempt = 0;
    let found = loop {
        attempt += 1;
        if attempt == 3 {
            break attempt;
        }
    };
    println!("{found}");
}
