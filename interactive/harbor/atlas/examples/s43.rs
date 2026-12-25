use std::path::Path;
fn main() {
    let path = Path::new("data/order.txt");
    if let Some(name) = path.file_name() {
        println!("{}", name.to_string_lossy());
    }
}
