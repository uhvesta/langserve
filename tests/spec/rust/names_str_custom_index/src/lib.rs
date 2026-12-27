// types: indexing `&str` with `Range<usize>` and custom DST `Txt` with `Index<Span>` resolves to `&str` (from rust-analyzer).
use core::ops::{Index, Range};
pub struct Span(pub usize, pub usize);
pub struct Txt(str);
impl Index<Span> for Txt {
    type Output = str;
    fn index(&self, idx: Span) -> &str {
        &self.0[idx.0..idx.1]
    }
}
pub fn slice_it(s: &str, r: Range<usize>) -> &str {
    let t = &s[r];
//      ^ type: &str
    t
}
pub fn slice_txt(txt: &Txt, sp: Span) -> &str {
    let u = &txt[sp];
//      ^ type: &str
    u
}
