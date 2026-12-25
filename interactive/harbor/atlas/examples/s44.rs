use std::fs::File;
fn main() -> std::io::Result<()> {
    {
        let _file = File::open("zone.txt")?;
    }
    println!("closed");
    Ok(())
}
