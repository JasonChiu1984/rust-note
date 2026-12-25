use harbor::{Store, api::router, runtime::Service};
use tokio::{net::TcpListener, signal, sync::oneshot};

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let path = std::env::var_os("HARBOR_DB").unwrap_or_else(|| "harbor.db".into());
    let mut args = std::env::args().skip(1);
    let command = args.next();
    let usage = "usage: harbor [audit|sweep|snapshot SEQ|committed SEQ|upgrade]";
    let through = match command.as_deref() {
        Some("snapshot" | "committed") => Some(args.next().ok_or(usage)?.parse::<i64>()?),
        None | Some("audit" | "sweep" | "upgrade") => None,
        _ => return Err(usage.into()),
    };
    if args.next().is_some() {
        return Err(usage.into());
    }
    if command.is_some() && !std::path::Path::new(&path).is_file() {
        return Err("database not found".into());
    }
    if command.as_deref() == Some("upgrade") {
        Store::upgrade(path)?;
        println!("schema v2");
        return Ok(());
    }
    let store = if command.is_some() {
        Store::existing(path)
    } else {
        Store::open(path)
    }
    .map_err(|e| e.to_string())?;
    if let Some(seq) = through {
        if command.as_deref() == Some("committed") {
            let report = store.committed(seq).map_err(|e| e.to_string())?;
            println!("{}", serde_json::to_string_pretty(&report)?);
        } else {
            println!("{}", serde_json::to_string_pretty(&store.snapshot(seq)?)?);
        }
        return Ok(());
    }
    match command.as_deref() {
        Some("audit") => {
            let mismatch = store.discrepancies()?;
            if !mismatch.is_empty() {
                return Err(format!("mismatch: {mismatch:?}").into());
            }
            println!("ledger balanced");
            return Ok(());
        }
        Some("sweep") => {
            println!("expired={}", store.sweep()?);
            return Ok(());
        }
        Some(_) => return Err(usage.into()),
        None => {}
    }
    let listener = TcpListener::bind("127.0.0.1:3100").await?;
    let service = Service::new(store);
    let (stop, rx) = oneshot::channel();
    let task = tokio::spawn(service.clone().worker(rx));
    eprintln!("http://127.0.0.1:3100");
    let outcome = axum::serve(listener, router(service))
        .with_graceful_shutdown(async {
            if let Err(err) = signal::ctrl_c().await {
                eprintln!("signal: {err}")
            }
        })
        .await;
    let _ = stop.send(());
    task.await?;
    outcome?;
    Ok(())
}
