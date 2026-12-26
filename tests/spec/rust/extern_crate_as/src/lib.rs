// `extern crate a as b;` in the root makes `b` a crate name in every module.
extern crate self as myself;
extern crate std as base;
pub struct Top(pub u8);
pub mod inner {
    use base::fmt::Debug;
    use myself::Top;
    pub fn f(t: &dyn Debug) -> Top {
        let v = base::vec::Vec::<u8>::new();
//          ^ type: Vec<u8>
        let n = myself::Top(v.len() as u8);
//          ^ type: Top
        let _ = format!("{t:?}");
        n
    }
}
pub mod other {
    use nowhere::Thing; // ERROR unresolved import
    pub type T = Thing;
}
