use axum::{body::to_bytes, response::IntoResponse};
use harbor::domain::Error;
use rusqlite::{Error as Sql, ffi};
use serde_json::Value;
use std::num::NonZeroU16;

#[tokio::main(flavor = "current_thread")]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1);
    let raw: NonZeroU16 = args.next().ok_or("missing code")?.parse()?;
    if args.next().is_some() {
        return Err("expected one code".into());
    }
    let cause = ffi::Error::new(i32::from(raw.get()));
    let failure = Sql::SqliteFailure(cause, Some("private".into()));
    let response = Error::Storage(failure).into_response();
    let status = response.status().as_u16();
    let body = to_bytes(response.into_body(), 1024).await?;
    let value: Value = serde_json::from_slice(&body)?;
    let message = value["error"].as_str().ok_or("missing error message")?;
    println!("{status} {message}");
    Ok(())
}
