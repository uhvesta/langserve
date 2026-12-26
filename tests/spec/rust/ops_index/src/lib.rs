// expressions/array, operator: indexing goes through Index with auto deref and can be by any key type.
use std::ops::{Index, IndexMut};
pub struct G(Vec<i16>);
impl Index<(u8, u8)> for G {
    type Output = i16;
    fn index(&self, (r, c): (u8, u8)) -> &i16 {
        &self.0[usize::from(r) * 8 + usize::from(c)]
    }
}
impl IndexMut<(u8, u8)> for G {
    fn index_mut(&mut self, (r, c): (u8, u8)) -> &mut i16 {
        &mut self.0[usize::from(r) * 8 + usize::from(c)]
    }
}
pub fn go(mut g: G, s: &str, v: &&Vec<u8>) {
    g[(1, 2)] += 1;
    let a = g[(0, 0)];
//      ^ type: i16
    let b = &s[1..];
//      ^ type: &str
    let c = v[0];
//      ^ type: u8
    let d = &v[..=1];
//      ^ type: &[u8]
}
pub fn bad(v: &[u8], i: u32) -> u8 {
    v[i] // ERROR slice indices are of type usize
}
