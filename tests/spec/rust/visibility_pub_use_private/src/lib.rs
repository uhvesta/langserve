// visibility-and-privacy: a private item cannot be re-exported more widely than it is.
pub mod m {
    fn private() {}
    pub(crate) struct C;
    pub(crate) use private as p; // ERROR cannot re-export a private item
}
pub use m::p; // ERROR private import
pub use m::C; // ERROR only public within the crate
