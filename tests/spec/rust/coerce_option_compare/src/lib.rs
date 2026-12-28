// The other side of `==` on an `Option` is one of the same type, so what is in `Some(..)` goes to it.
pub fn count(e: Option<&u8>, v: &[&u8]) -> usize {
    v.iter().filter(|s| e != Some(s)).count()
}
pub fn bad(e: Option<&u8>, v: char) -> bool {
    e == Some(v) // ERROR a char
}
