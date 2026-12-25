use harbor::domain::{Action, Error, Hold, Line, Order, Status};
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1);
    let input = args.next().ok_or("expected one action@time")?;
    if args.next().is_some() {
        return Err("too many arguments".into());
    }
    let (name, seconds) = input.split_once('@').ok_or("expected action@time")?;
    let action = match name {
        "confirm" => Action::Confirm,
        "expire" => Action::Expire,
        _ => return Err("expected confirm or expire".into()),
    };
    let now: i64 = seconds.parse()?;
    if seconds.len() != 3 || !(100..=999).contains(&now) {
        return Err("expected 100..999".into());
    }
    let order = Order {
        request: Hold {
            id: "o".into(),
            ttl: 60,
            lines: vec![Line {
                sku: "A".into(),
                qty: 1,
            }],
        },
        expires: 160,
        status: Status::Held,
    };
    match order.next(action, now) {
        Ok(status) => println!("{status:?}"),
        Err(Error::Conflict) => println!("Conflict"),
        Err(other) => return Err(other.into()),
    }
    Ok(())
}
