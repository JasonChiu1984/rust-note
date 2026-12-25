#[tokio::main(flavor = "current_thread")]
async fn main() {
    let (tx, mut rx) = tokio::sync::mpsc::channel::<i32>(1);
    tx.send(0).await.expect("receiver exists");
    drop(tx);
    while let Some(value) = rx.recv().await {
        println!("{value}");
    }
    println!("closed");
}
