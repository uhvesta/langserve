use crate::Perm;
pub fn go() {
    let a = Perm::empty();
//      ^ type: Perm
    let b = a | Perm::WRITE;
//      ^ type: Perm
    let c = b.bits();
//      ^ type: u32
    let d = b.contains(Perm::READ);
    let e = d;
//      ^ type: bool
    let _ = (c, e, a == b);
}
