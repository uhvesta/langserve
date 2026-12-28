// items/use-declarations: two named imports of one name in one namespace conflict.
pub mod a {
    pub struct S;
    pub fn t() {}
}
pub mod b {
    pub struct S;
    #[allow(non_camel_case_types)]
    pub struct t {}
}
use a::t;
use b::t;
use a::S;
use b::S; // ERROR defined multiple times
macro_rules! cfg_never {
    ($($i:item)*) => {
        $(#[cfg(any())]
        $i)*
    };
}
pub mod by_build {
    pub use super::a::S;
    cfg_never! {
        pub use super::b::S;
    }
}
