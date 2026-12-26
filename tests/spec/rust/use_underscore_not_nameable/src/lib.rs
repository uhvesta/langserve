// items/use-declarations: a trait imported as _ is usable but cannot be named.
pub mod t {
    pub trait Hello {
        fn hello(&self) -> u8 {
            1
        }
    }
    impl Hello for u8 {}
}
use t::Hello as _;
pub fn go() -> u8 {
    5u8.hello()
}
pub fn bad(x: &dyn Hello) {} // ERROR cannot find trait
