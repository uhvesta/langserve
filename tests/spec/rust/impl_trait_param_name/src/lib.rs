// A parameter written `impl Bound` goes by the text it is written with, as in the compiler's messages.
use std::fmt::Debug;
pub type Id = Vec<u8>;
pub struct S(u8);
impl S {
    pub fn with<T>(&mut self, f: impl FnOnce(&mut Self) -> T) -> T {
        f(self)
//      ^ type: impl FnOnce(&mut Self) -> T
    }
}
pub fn each(id: Id, mut call: impl FnMut(Id), show: &(impl Debug + ?Sized)) {
    call(id);
//  ^ type: impl FnMut(Id)
    let s = show;
//      ^ type: &impl Debug + ?Sized
    let _ = s;
}
pub fn laid_out(
    pairs: impl IntoIterator<
        Item = (
            impl Into<u8>,
            Vec<impl Fn((u8,), u8,)>,
        ),
    >,
    one: impl Into<(u8,)>+Clone,
) {
    let p = pairs;
//      ^ type: impl IntoIterator<Item = (impl Into<u8>, Vec<impl Fn((u8,), u8)>)>
    let o = one;
//      ^ type: impl Into<(u8,)> + Clone
    let _ = (p, o);
}
// Many of them, in two files: each keeps its own name.
pub mod other;
pub fn f0(x: impl Into<u8>) {
    other::f0(1u8);
    other::f1(1u8);
    other::f2(1u8);
    other::f3(1u8);
    other::f4(1u8);
    other::f5(1u8);
    other::f6(1u8);
    other::f7(1u8);
    other::f8(1u8);
    other::f9(1u8);
    other::f10(1u8);
    other::f11(1u8);
    let a = x;
//      ^ type: impl Into<u8>
    let _ = a;
}
pub fn f1(x: impl Into<u8>) {
    other::f0(1u8);
    other::f1(1u8);
    other::f2(1u8);
    other::f3(1u8);
    other::f4(1u8);
    other::f5(1u8);
    other::f6(1u8);
    other::f7(1u8);
    other::f8(1u8);
    other::f9(1u8);
    other::f10(1u8);
    other::f11(1u8);
    let a = x;
//      ^ type: impl Into<u8>
    let _ = a;
}
pub fn f2(x: impl Into<u8>) {
    other::f0(1u8);
    other::f1(1u8);
    other::f2(1u8);
    other::f3(1u8);
    other::f4(1u8);
    other::f5(1u8);
    other::f6(1u8);
    other::f7(1u8);
    other::f8(1u8);
    other::f9(1u8);
    other::f10(1u8);
    other::f11(1u8);
    let a = x;
//      ^ type: impl Into<u8>
    let _ = a;
}
