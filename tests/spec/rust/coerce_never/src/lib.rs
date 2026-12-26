// type-coercions, divergence: a diverging expression fits any type, and code after it still checks.
pub fn stop() -> ! {
    panic!()
}
pub fn go(o: Option<u8>) -> String {
    let a: String = match o {
        Some(_) => return String::new(),
        None => stop(),
    };
}
pub fn values(o: Option<u8>) {
    let v = match o {
//      ^ type: u8
        Some(v) => v,
        None => return,
    };
    let w = if true { loop {} } else { 'c' };
//      ^ type: char
}
pub fn bad() -> u8 {
    loop {
        break; // ERROR mismatched types
    }
}
