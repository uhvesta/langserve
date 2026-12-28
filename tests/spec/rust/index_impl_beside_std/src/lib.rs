// expressions, indexing: an impl of Index for str of one's own leaves ranges what the library makes of them.
use std::ops::Index;
pub struct Span(pub usize, pub usize);
impl Index<Span> for str {
    type Output = str;
    fn index(&self, i: Span) -> &str {
        &self[i.0..i.1]
    }
}
pub fn from(s: &str, i: usize) -> Option<char> {
    let c = s[i..].chars().next();
//      ^ type: Option<char>
    c
}
pub fn own(s: &str) -> Option<char> {
    let c = s[Span(0, 1)].chars().next();
//      ^ type: Option<char>
    c
}
pub fn wrong(s: &str, i: usize) -> u8 {
    let n = s[i..].chars().next();
    let m = s[..2].len();
    let _ = (n, m);
    "x" // ERROR mismatched types
}
