fn main() {
    let row = "A,,B";
    let fields: Vec<_> = row.split(',').collect();
    println!("{}", fields.len());
}
