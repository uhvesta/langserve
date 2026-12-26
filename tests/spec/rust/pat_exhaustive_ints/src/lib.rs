// patterns, exhaustiveness: ranges must cover the whole type.
pub fn ok(v: u8, w: i8, c: char) -> u8 {
    let a = match v {
        0 => 0,
        1..=127 => 1,
        128.. => 2,
    };
    let b = match w {
        ..0 => 0,
        0 => 1,
        1.. => 2,
    };
    let d = match c {
        '\0'..='\u{D7FF}' => 0,
        '\u{E000}'..='\u{10FFFF}' => 1,
    };
    a + b + d
}
pub fn gap(v: u8) -> u8 {
    match v { // ERROR non-exhaustive patterns
        0..=10 => 0,
        12.. => 1,
    }
}
pub fn wide(v: u64) -> u8 {
    match v { // ERROR non-exhaustive patterns
        0..=100 => 0,
    }
}
