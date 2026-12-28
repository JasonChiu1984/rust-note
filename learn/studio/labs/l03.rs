use std::io::{self, BufRead};
fn main() {
    let (mut low, mut high, mut rain) = (f64::INFINITY, f64::NEG_INFINITY, 0.0);
    let mut last = None;
    let mut n = 0;
    for raw in io::stdin().lock().lines() {
        let row = raw.unwrap();
        let f: Vec<_> = row.split_whitespace().collect();
        assert_eq!(f.len(), 3, "columns");
        let stamp = if f[0].len() == 5 {
            format!("2000-01-01T{}", f[0])
        } else {
            f[0].to_string()
        };
        let fmt = "%Y-%m-%dT%H:%M";
        let point = chrono::NaiveDateTime::parse_from_str(&stamp, fmt).expect("weather row");
        assert!(
            point.format(fmt).to_string() == stamp && stamp.ends_with(":00"),
            "weather row"
        );
        if let Some(prev) = last {
            assert!(
                point.signed_duration_since(prev) == chrono::Duration::hours(1),
                "weather row"
            );
        }
        let t: f64 = f[1].parse().expect("temperature");
        let mm: f64 = f[2].parse().expect("mm");
        assert!(t.is_finite() && mm.is_finite() && mm >= 0.0, "weather row");
        low = low.min(t);
        high = high.max(t);
        rain += mm;
        last = Some(point);
        n += 1;
    }
    assert!(n > 0, "empty");
    println!("{n} h  {low:.1}–{high:.1} °C  {rain:.1} mm");
}
