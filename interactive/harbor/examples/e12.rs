use tokio::sync::{mpsc, oneshot};
#[tokio::main(flavor = "current_thread")]
async fn main() {
    let (tx, mut rx) = mpsc::channel::<(u32, oneshot::Sender<bool>)>(2);
    let worker = tokio::spawn(async move {
        let mut left = 5;
        while let Some((qty, reply)) = rx.recv().await {
            let ok = qty > 0 && qty <= left;
            if ok {
                left -= qty
            }
            let _ = reply.send(ok);
        }
        left
    });
    for qty in [3, 4] {
        let (reply, result) = oneshot::channel();
        tx.send((qty, reply)).await.unwrap();
        println!("{qty} → {}", result.await.unwrap());
    }
    drop(tx);
    assert_eq!(worker.await.unwrap(), 2);
}
