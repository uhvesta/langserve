// types/inferred: a variable no use fixes is an error.
pub fn a() {
    let x = None; // ERROR type annotations needed
}
pub fn b() {
    let v = Vec::new(); // ERROR type annotations needed
}
pub fn c() {
    let _ = "1".parse().unwrap(); // ERROR type annotations needed
}
pub fn d(items: &[u8]) {
    let s = items.iter().map(|&x| u32::from(x)).sum(); // ERROR type annotations needed
    println!("{s}");
}
