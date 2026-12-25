fn main() {
    let (blocked, paid, admin) = (false, false, true);
    let ok = !blocked && (paid || admin);
    let decision = if ok { "allow" } else { "deny" };
    println!("{decision}");
}
