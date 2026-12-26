// preludes, extern crates: the library side, with exported macro and re-export.
pub mod shapes {
    pub struct Sq(pub u32);
    impl Sq {
        pub fn area(&self) -> u32 {
            self.0 * self.0
        }
        pub(crate) fn secret(&self) -> u32 {
            self.0
        }
    }
}
pub use shapes::Sq as Square;
#[macro_export]
macro_rules! square {
    ($n:expr) => {
        $crate::Square($n)
    };
}
pub(crate) fn internal() {}
