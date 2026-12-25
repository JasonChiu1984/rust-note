enum Value {
    Count(i32),
    Text(&'static str),
}
fn kind(value: Value) -> &'static str {
    match value {
        Value::Count(_n) => "count",
        Value::Text(_s) => "text",
    }
}
fn main() {
    let a = kind(Value::Count(7));
    let b = kind(Value::Text("A"));
    println!("{a} {b}");
}
