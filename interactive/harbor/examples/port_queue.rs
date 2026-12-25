use std::io::{self, BufRead};
use tokio::sync::mpsc;
async fn produce(values: Vec<u32>, jobs: mpsc::Sender<u32>) {
    for qty in values {
        if jobs.send(qty).await.is_err() {
            return;
        }
    }
}
#[tokio::main(flavor = "current_thread")]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut values = Vec::new();
    for row in io::stdin().lock().lines() {
        values.push(row?.parse()?);
    }
    let (tx, mut rx) = mpsc::channel(2);
    let producer = tokio::spawn(produce(values, tx));
    let mut left = 10;
    while let Some(qty) = rx.recv().await {
        if qty > 0 && qty <= left {
            left -= qty;
            println!("OK {left}")
        } else {
            println!("NO {left}")
        }
    }
    producer.await?;
    Ok(())
}
