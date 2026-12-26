// visibility-and-privacy: a pub item in a private module is reachable only through a re-export.
pub mod m {
    mod secret {
        pub struct Key(pub u8);
        pub struct Other;
    }
    pub use secret::Key;
}
pub fn ok() -> u8 {
    m::Key(1).0
}
pub fn bad() {
    let _ = m::secret::Other; // ERROR private module
}
