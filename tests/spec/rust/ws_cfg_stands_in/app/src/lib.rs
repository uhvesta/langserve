// A module takes the place of a crate that is optional.
#[cfg(not(feature = "ids"))]
mod ids {
    pub struct Id(u32);
}
pub struct Call(pub ids::Id);
#[cfg(feature = "ids")]
pub mod used {
    use ids;
    pub fn call() -> crate::Call {
        crate::Call(ids::Id::new(1))
    }
}
#[cfg(feature = "ids")]
pub fn bad() -> Call {
    1 // ERROR a number is no call
}
