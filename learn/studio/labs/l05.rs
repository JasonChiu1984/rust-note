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
    assert!(b.len() == 28 && &b[..4] == b"ACKF", "ACK length");
    let read = |i: usize| u32::from_le_bytes(b[i..i + 4].try_into().unwrap());
    assert!(
        read(4) == 28 && read(8) == 0 && read(12) >= 8192 && read(16) >= 8192,
        "ACK fields"
    );
    println!(
        "RX {}  TX {}  MaxMessage {}  MaxChunk {}",
        read(12),
        read(16),
        read(20),
        read(24)
    );
}
