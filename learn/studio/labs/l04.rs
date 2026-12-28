use std::io::{self, Read};
fn main() {
    let mut text = String::new();
    io::stdin().lock().read_to_string(&mut text).unwrap();
    let b: Vec<u8> = text
        .split_whitespace()
        .map(|s| {
            assert!(
                s.len() == 2 && s.bytes().all(|c| c.is_ascii_hexdigit()),
                "hex"
            );
            u8::from_str_radix(s, 16).unwrap()
        })
        .collect();
    assert!(
        b.len() >= 7
            && b[..4] == [0, 7, 0, 0]
            && b[6] == 1
            && usize::from(u16::from_be_bytes([b[4], b[5]])) + 6 == b.len(),
        "MBAP"
    );
    if b.len() == 9 && b[7] == 0x83 {
        panic!("Modbus exception {:02X}", b[8])
    }
    assert!(b.len() == 11 && b[7..9] == [3, 2], "byte count");
    let raw = i16::from_be_bytes([b[9], b[10]]);
    println!("{:.1} °C", f64::from(raw) / 10.0);
}
