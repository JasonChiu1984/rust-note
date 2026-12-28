use std::io::{self, BufRead};
fn main() {
    let mut prices = Vec::new();
    let mut last = String::new();
    for raw in io::stdin().lock().lines() {
        let row = raw.unwrap();
        let parts: Vec<_> = row.split_whitespace().collect();
        assert_eq!(parts.len(), 2, "columns");
        let day = chrono::NaiveDate::parse_from_str(parts[0], "%Y-%m-%d").expect("date or price");
        assert!(
            day.to_string() == parts[0] && !parts[0].starts_with("0000") && parts[0].len() == 10,
            "date or price"
        );
        let price: f64 = parts[1].parse().expect("price");
        assert!(
            parts[0] > last.as_str() && price.is_finite() && price > 0.0,
            "date or price"
        );
        last = parts[0].into();
        prices.push(price);
    }
    assert!(prices.len() >= 3, "need 3 closes");
    let p = &prices[prices.len() - 3..];
    let change = 100.0 * (p[2] / p[1] - 1.0);
    let ma = p.iter().sum::<f64>() / 3.0;
    println!("{last}  Δ {change:.2}%  MA3 {ma:.2}");
}
