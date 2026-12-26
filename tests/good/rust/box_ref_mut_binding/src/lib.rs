use std::mem;
pub struct Rep { pub sub: Box<Hir> }
pub enum Kind { Empty, Rep(Rep) }
pub struct Hir { pub kind: Kind }
impl Hir {
    pub fn empty() -> Hir { Hir { kind: Kind::Empty } }
}
pub fn f(mut e: Hir, stack: &mut Vec<Hir>) {
    match e.kind {
        Kind::Empty => {}
        Kind::Rep(ref mut x) => stack.push(mem::replace(&mut x.sub, Hir::empty())),
    }
}
