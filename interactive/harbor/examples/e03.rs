fn trim_stock(bins: &mut [u32], qty: u32) -> bool {
    let Some(first) = bins.first_mut() else {
        return false;
    };
    let Some(rest) = first.checked_sub(qty) else {
        return false;
    };
    *first = rest;
    true
}
fn main() {
    let mut bins = vec![7, 4];
    let view = &bins[..];
    assert_eq!(view[0], 7);
    assert!(trim_stock(&mut bins, 3));
    assert!(!trim_stock(&mut bins, 9));
    assert!(!trim_stock(&mut [], 1));
    assert_eq!(bins, [4, 4]);
    println!("{bins:?}");
}
