// types/trait-object: auto traits are part of the object type and only auto traits may be added.
use std::fmt::{Debug, Display};
pub fn need_send<T: Send + ?Sized>(_: &T) {}
pub fn ok(a: &(dyn Debug + Send + Sync)) {
    need_send(a);
}
pub fn bad(a: &dyn Debug) {
    need_send(a); // ERROR cannot be sent between threads
}
pub fn two(_: &(dyn Debug + Display)) {} // ERROR only auto traits can be used as additional traits
