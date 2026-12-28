// accepted: what is written as an alias in a macro's call may come out as a struct, with functions of
// its own.
pub mod wide {
    pub struct Map<F, G> {
        pub f: F,
        pub g: G,
    }
    impl<F, G> Map<F, G> {
        pub fn new(f: F, g: G) -> Map<F, G> {
            Map { f, g }
        }
    }
}
use wide::Map;

macro_rules! opaque {
    (pub type $name:ident<$p:ident> = $actual:ty;) => {
        pub struct $name<$p> {
            pub inner: $actual,
        }
        impl<$p> $name<$p> {
            pub fn new(inner: $actual) -> Self {
                Self { inner }
            }
        }
    };
}
opaque! {
    pub type Opaque<F> = Map<F, fn(u8) -> u8>;
}

pub fn make<F>(f: F) -> Opaque<F> {
    let m = Map::new(f, id as fn(u8) -> u8);
    Opaque::new(m)
}
pub fn inner<F>(o: Opaque<F>) -> Map<F, fn(u8) -> u8> {
    o.inner
}
fn id(x: u8) -> u8 {
    x
}
