use thiserror::Error;
#[derive(Debug, Error)]
enum AmountError {
    #[error("expected integer")]
    Parse(#[from] std::num::ParseIntError),
    #[error("outside 1..=32")]
    Range,
}
fn amount(s: &str) -> Result<u16, AmountError> {
    let n = s.trim().parse::<u16>()?;
    if !(1..=32).contains(&n) {
        return Err(AmountError::Range);
    }
    Ok(n)
}
fn main() {
    assert!(matches!(amount("-1"), Err(AmountError::Parse(_))));
    assert!(matches!(amount("33"), Err(AmountError::Range)));
    println!("{:?}", amount(" 8 "));
}
