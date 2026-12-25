use serde::{Deserialize, Serialize};
#[derive(Serialize, Deserialize, Debug)]
#[serde(deny_unknown_fields)]
struct Input {
    sku: String,
    #[serde(default)]
    qty: u32,
}
fn read(raw: &str) -> Result<Input, serde_json::Error> {
    serde_json::from_str(raw)
}
fn main() -> Result<(), serde_json::Error> {
    let row = read(r#"{"sku":"A"}"#)?;
    assert_eq!(row.qty, 0);
    assert!(read(r#"{"sku":"A","count":3}"#).is_err());
    println!("{}", serde_json::to_string(&row)?);
    Ok(())
}
