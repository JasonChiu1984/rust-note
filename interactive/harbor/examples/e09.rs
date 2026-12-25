fn dispatch<T>(job: impl FnOnce() -> T) -> T {
    job()
}
fn main() {
    let mut picked = Vec::new();
    let mut add = |n| picked.push(n);
    add(4);
    add(5);
    let sum = || picked.iter().sum::<i32>();
    assert_eq!((sum(), sum()), (9, 9));
    let batch = dispatch(move || picked);
    assert_eq!(batch.len(), 2);
    println!("{batch:?}");
}
