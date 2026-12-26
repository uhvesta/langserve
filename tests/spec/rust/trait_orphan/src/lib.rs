// items/implementations, orphan rules: a local type or trait is needed, and the local type must cover T.
use std::fmt;
pub struct Local<T>(pub T);
pub trait Mine {}
impl Mine for Vec<u8> {}
impl<T> fmt::Display for Local<T> {
    fn fmt(&self, _: &mut fmt::Formatter<'_>) -> fmt::Result {
        Ok(())
    }
}
impl From<Local<u8>> for u8 {
    fn from(l: Local<u8>) -> u8 {
        l.0
    }
}
impl Clone for Vec<Local<u8>> {} // ERROR only traits defined in the current crate
impl Default for (u8, u8) {} // ERROR only traits defined in the current crate
impl u8 {} // ERROR cannot define inherent impl for primitive type
