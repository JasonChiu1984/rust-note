fn parse(text: &str) -> Result<String, &'static str> {
    let mut args = text.split(',');
    let command = args.next().ok_or("usage")?;
    let through = match command {
        "snapshot" | "committed" => {
            let input = args.next().ok_or("usage")?;
            Some(input.parse::<i64>().map_err(|_| "sequence")?)
        }
        "audit" | "sweep" | "upgrade" => None,
        _ => return Err("usage"),
    };
    if args.next().is_some() {
        return Err("usage");
    }
    Ok(match through {
        Some(n) => format!("{command} {n}"),
        None => command.to_owned(),
    })
}

fn main() -> Result<(), &'static str> {
    let mut args = std::env::args().skip(1);
    let text = args.next().ok_or("missing command")?;
    if args.next().is_some() {
        return Err("expected one command");
    }
    println!("{}", parse(&text).unwrap_or_else(str::to_owned));
    Ok(())
}
