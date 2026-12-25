trait Policy {
    fn accepts(&self, qty: u32) -> bool;
}
struct Cap(u32);
impl Policy for Cap {
    fn accepts(&self, qty: u32) -> bool {
        (1..=self.0).contains(&qty)
    }
}
fn count<P: Policy + ?Sized>(p: &P, rows: &[u32]) -> usize {
    rows.iter().filter(|&&n| p.accepts(n)).count()
}
fn main() {
    let small = Cap(3);
    let rows = [1, 3, 5];
    assert_eq!(count(&small, &rows), 2);
    let rules: Vec<Box<dyn Policy>> = vec![Box::new(small), Box::new(Cap(5))];
    let result: Vec<_> = rules.iter().map(|p| count(p.as_ref(), &rows)).collect();
    println!("{result:?}");
}
