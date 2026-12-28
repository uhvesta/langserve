#![allow(non_snake_case)]
// A name in capitals binds as well, when nothing else has it.
pub fn tag(n: u8) -> Option<u32> {
    if n > 1 { Some(1) } else { None }
}
pub fn a() -> u32 {
    if let Some(A2B0) = tag(3) {
        return A2B0;
    }
    match tag(1) {
        Some(B2A0) if B2A0 > 1 => B2A0,
        Some(X) => X + 1,
        None => 0,
    }
}
pub fn b() -> u32 {
    let _ = tag(2);
    A2B0 // ERROR of another function
}
pub fn c(n: u8) -> u32 {
    match n {
        1 => u32::from(ONE), // ERROR in what an arm gives, no pattern
        2 => 2,
        _ => 0,
    }
}
pub fn d(p: (Option<u32>, u8)) -> u32 {
    match p {
        (Some(BIG), 1) => BIG,
        _ => 0,
    }
}
