async fn work() -> i32 {
    42
}
#[tokio::main(flavor = "current_thread")]
async fn main() -> Result<(), tokio::task::JoinError> {
    let task = tokio::spawn(work());
    let result = task.await?;
    println!("{result}");
    Ok(())
}
