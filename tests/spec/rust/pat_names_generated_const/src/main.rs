// patterns: a name that a build script may have made a constant of is no variable missing from the other side.
mod ffi {
    include!(concat!(env!("OUT_DIR"), "/bindings.rs"));
}
mod named {
    pub fn go(v: (u32, u32)) -> u32 {
        match v {
            (a, 1) | (1, b) => 1, // ERROR not bound in all patterns
            _ => 0,
        }
    }
}
use ffi::*;
fn go(v: u32) -> u8 {
    match v {
        LOW | HIGH => 1,
        _ => 0,
    }
}
fn pair(v: (u32, u32)) -> bool {
    matches!(v, (LOW, LOW))
}
mod within {
    pub fn go(v: super::ffi::Kind) -> u8 {
        use super::ffi::Kind::*;
        match v {
            One | Two => 1,
        }
    }
}
fn main() {
    println!("{} {} {}", go(1), pair((1, 1)), named::go((1, 2)) + within::go(ffi::Kind::Two) as u32);
}
