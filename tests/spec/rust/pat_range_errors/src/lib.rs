// patterns, range patterns: bounds are ordered constants of the scrutinee's type.
pub fn a(v: u8) {
    match v {
        10..=1 => {} // ERROR lower bound greater than upper
        _ => {}
    }
}
pub fn b(v: u8) {
    match v {
        0..=5u16 => {} // ERROR mismatched types
        _ => {}
    }
}
