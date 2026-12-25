#[derive(Debug, PartialEq)]
enum Slot {
    Open(u32),
    Locked,
}
impl Slot {
    fn reserve(self, n: u32) -> Result<Self, &'static str> {
        match self {
            Self::Locked => Err("locked"),
            Self::Open(left) if n > 0 && n <= left => Ok(Self::Open(left - n)),
            Self::Open(_) => Err("invalid amount"),
        }
    }
}
fn main() {
    let next = Slot::Open(8).reserve(3);
    assert_eq!(next, Ok(Slot::Open(5)));
    assert_eq!(Slot::Locked.reserve(1), Err("locked"));
    assert_eq!(Slot::Open(8).reserve(0), Err("invalid amount"));
    assert_eq!(Slot::Open(8).reserve(8), Ok(Slot::Open(0)));
    assert_eq!(Slot::Open(8).reserve(9), Err("invalid amount"));
    println!("{next:?}");
}
