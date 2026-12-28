// A trait imported by another name, or by none, is in scope wherever a glob opens the module.
pub mod kinds;
pub mod small;
use kinds::{Ring as KindRing, Turn as _};

/// Has the name that the other goes by at home.
pub trait Ring {
    fn hush(&self) {}
}

pub struct Bell(pub u8);
pub struct Dial<S>(pub S);

mod inner {
    use super::*;
    pub fn f(b: Bell) {
        let n = b.ring(1u16);
        let _: () = n; // ERROR
        let t = b.turn();
        let _: () = t; // ERROR
    }
    mod deep {
        use super::*;
        pub fn g(b: Bell) -> u16 { b.ring(2) }
    }
}

mod by_prelude {
    use crate::kinds::prelude::*;
    pub fn h(b: crate::Bell) {
        let c = b.toll();
        let _: () = c; // ERROR
        b.spin(); // ERROR
    }
}
