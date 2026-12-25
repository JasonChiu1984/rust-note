fn add(a: i32, b: i32) -> i32 {
    a + b
}
#[test]
fn addition() {
    assert_eq!(add(2, 3), 5);
}
#[test]
fn zero() {
    assert_eq!(add(7, 0), 7);
}
