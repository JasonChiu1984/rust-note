use std::io::{self, BufRead, Cursor};
fn total(reader: impl BufRead) -> io::Result<u64> {
    let mut sum = 0u64;
    for (i, row) in reader.lines().enumerate() {
        let invalid = || io::Error::new(io::ErrorKind::InvalidData, format!("row {}", i + 1));
        let n = row?.trim().parse::<u64>().map_err(|_| invalid())?;
        sum = sum.checked_add(n).ok_or_else(invalid)?;
    }
    Ok(sum)
}
fn main() -> io::Result<()> {
    assert_eq!(total(Cursor::new("1\nx")).unwrap_err().to_string(), "row 2");
    println!("{}", total(Cursor::new("2\n5\n8"))?);
    Ok(())
}
