// expressions: comparison operators cannot be chained.
pub fn a(x: u8) -> bool {
    1 < x < 3 // ERROR comparison operators cannot be chained
}
