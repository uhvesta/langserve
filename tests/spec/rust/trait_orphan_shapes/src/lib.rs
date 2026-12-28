// orphan rules: references, boxes and trait objects count as what they hold; a type before the parameter saves it.
use std::fmt;
pub struct Mine;
pub trait Local {}
pub struct Wrap<T>(pub T);
impl fmt::Display for Box<Mine> {
    fn fmt(&self, _: &mut fmt::Formatter<'_>) -> fmt::Result {
        Ok(())
    }
}
impl From<&Mine> for Vec<u8> {
    fn from(_: &Mine) -> Vec<u8> {
        Vec::new()
    }
}
impl<T> From<Wrap<T>> for Vec<T> {
    fn from(w: Wrap<T>) -> Vec<T> {
        vec![w.0]
    }
}
impl<T> PartialEq<T> for Wrap<T> {
    fn eq(&self, _: &T) -> bool {
        true
    }
}
impl dyn Local {
    pub fn go(&self) {}
}
impl<T: Local> Local for Vec<T> {}
impl<T> Local for (T, u8) {}
impl<T> From<Mine> for Option<T> { // ERROR only traits defined in the current crate
    fn from(_: Mine) -> Option<T> {
        None
    }
}
impl Vec<Mine> { // ERROR cannot define inherent impl for a type outside of the crate
    pub fn go(&self) {}
}
impl [Mine] { // ERROR cannot define inherent impl for primitive type
    pub fn go(&self) {}
}
pub trait Sendable: Send {}
pub fn many(_: &(dyn Local + Send + Sync + 'static), _: Box<dyn Fn(u8) -> u8 + Send>) {}
pub fn two(_: Box<dyn Local + Sendable>) {} // ERROR only auto traits can be used as additional traits
