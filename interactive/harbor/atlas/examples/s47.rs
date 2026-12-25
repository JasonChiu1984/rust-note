use tokio::sync::mpsc::{self, error::TrySendError};
fn main() {
    let (tx, _rx) = mpsc::channel(2);
    tx.try_send(1).expect("slot 1");
    tx.try_send(2).expect("slot 2");
    match tx.try_send(3) {
        Err(TrySendError::Full(_)) => println!("full"),
        Err(TrySendError::Closed(_)) => println!("closed"),
        Ok(()) => println!("accepted"),
    }
}
