use std::{sync::mpsc::sync_channel, thread};
fn main() {
    let (tx, rx) = sync_channel(2);
    let sender = thread::spawn(move || {
        for n in 1..=4 {
            if tx.send(n).is_err() {
                break;
            }
        }
    });
    let total: i32 = rx.iter().sum();
    sender.join().unwrap();
    assert_eq!(total, 10);
    println!("total={total}");
}
