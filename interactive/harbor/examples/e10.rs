use std::{
    sync::{Arc, Mutex},
    thread,
};
fn main() {
    let available = Arc::new(Mutex::new(5_u32));
    let jobs: Vec<_> = (0..4)
        .map(|_| {
            let shared = Arc::clone(&available);
            thread::spawn(move || {
                let mut left = shared.lock().expect("lock poisoned");
                if *left < 2 {
                    return 0;
                }
                *left -= 2;
                2
            })
        })
        .collect();
    let sold: u32 = jobs.into_iter().map(|h| h.join().unwrap()).sum();
    let left = *available.lock().unwrap();
    assert_eq!((left, sold), (1, 4));
    println!("left={left} sold={sold}");
}
