fn main() -> std::io::Result<()> {
    let text = std::fs::read_to_string("zone.txt")?;
    print!("{text}");
    Ok(())
}
