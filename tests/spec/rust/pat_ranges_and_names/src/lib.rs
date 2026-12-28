// patterns: ranges run upwards, a static's name binds nothing, a constant's name takes one value.
pub const LIMIT: u8 = 1;
pub static SEEN: u8 = 2;
pub fn go(v: i8, c: char) -> u8 {
    match v {
        -5..=3 => 1,
        4..5 => 2,
        7..=7 => 3,
        LIMIT_I => 4,
        _ => match c {
            'a'..='z' => 5,
            'z'..='a' => 6, // ERROR lower bound greater than upper
            _ => 7,
        },
    }
}
const LIMIT_I: i8 = 9;
pub fn bad(v: u8) -> u8 {
    match v {
        5..5 => 0, // ERROR lower bound must be less than upper
        LIMIT => 1,
        SEEN => 2, // ERROR match bindings cannot shadow statics
    }
}
pub fn inner() -> u8 {
    let r#seen = SEEN;
    let LIMIT = 1u8 else { return 0 };
    let LIMIT = seen; // ERROR refutable pattern
    1
}
