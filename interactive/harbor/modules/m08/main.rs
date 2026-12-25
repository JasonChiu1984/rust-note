use std::sync::Arc;
use tokio::sync::{Semaphore, TryAcquireError};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1);
    let steps = args.next().ok_or("missing sequence")?;
    if args.next().is_some() {
        return Err("expected one sequence".into());
    }
    let slots = Arc::new(Semaphore::new(8));
    let mut held = Vec::new();
    let mut trace = String::new();
    for step in steps.chars() {
        trace.push(match step {
            'a' => match slots.clone().try_acquire_owned() {
                Ok(permit) => {
                    held.push(permit);
                    'A'
                }
                Err(TryAcquireError::NoPermits) => 'B',
                Err(err) => return Err(err.into()),
            },
            'r' => {
                if held.pop().is_some() {
                    'R'
                } else {
                    'E'
                }
            }
            _ => return Err("use a or r".into()),
        });
    }
    println!("{trace}");
    Ok(())
}
