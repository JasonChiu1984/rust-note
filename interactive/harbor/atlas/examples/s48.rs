#[tokio::main(flavor = "current_thread")]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let (tx, mut rx) = tokio::sync::mpsc::channel(1);
    tx.send(7).await?;
    let value = rx.recv().await.ok_or("closed")?;
    println!("{value}");
    Ok(())
}
