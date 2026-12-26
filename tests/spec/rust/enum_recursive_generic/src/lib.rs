// items/enumerations: a recursive generic enum through Box, matched deeply with auto deref.
pub enum List<T> {
    Nil,
    Cons(T, Box<List<T>>),
}
use List::{Cons, Nil};
impl<T: Copy + std::iter::Sum> List<T> {
    pub fn total(&self) -> T {
        let mut cur = self;
        let mut out = Vec::new();
//              ^ type: Vec<T>
        while let Cons(h, t) = cur {
            out.push(*h);
            cur = t;
        }
        out.into_iter().sum()
    }
}
pub fn go() -> u32 {
    let l = Cons(1, Box::new(Cons(2, Box::new(Nil))));
//      ^ type: List<u32>
    l.total()
}
