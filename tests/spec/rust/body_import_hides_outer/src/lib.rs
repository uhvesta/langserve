// use-declarations: what a body imports hides the item outside of it, also when the import leads nowhere.
pub trait Digest {
    fn len(&self) -> usize;
}
pub mod other {
    pub struct Digest;
    impl Digest {
        pub fn import(a: u8) -> u8 {
            a
        }
    }
}
pub fn known() -> u8 {
    use crate::other::Digest;
    Digest::import(1)
}
pub fn lost() -> u8 {
    use ::nowhere::Digest; // ERROR nowhere
    Digest::import(1)
}
