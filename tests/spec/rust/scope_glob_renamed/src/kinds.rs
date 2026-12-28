pub trait Ring {
    fn ring(&self, n: u16) -> u16 { n }
}
pub trait Turn {
    fn turn(&self) -> char { 'a' }
}
pub trait Toll {
    fn toll(&self) -> i8 { 1 }
}
pub trait Spin {
    fn spin(&self) {}
}
impl<T> Ring for T {}
impl<T> Turn for T {}
impl<T> Toll for T {}
impl<T> Spin for T {}

pub mod prelude {
    pub use super::Toll as _;
    pub use super::extra::*;
    // Seen in here only.
    #[allow(unused_imports)]
    use super::Spin as _;
}

pub mod extra {
    pub use super::super::Bell as Gong;
}
