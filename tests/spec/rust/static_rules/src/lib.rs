// items/static-items: a static is a place with a constant initializer, shared statics must be Sync.
use std::cell::Cell;
use std::sync::atomic::{AtomicUsize, Ordering};
pub static N: AtomicUsize = AtomicUsize::new(0);
pub static NAMES: &[&str] = &["a"];
pub fn ok() -> usize {
    let n = N.fetch_add(1, Ordering::SeqCst);
//      ^ type: usize
    let first = NAMES[0];
//      ^ type: &str
    n + first.len()
}
pub static BAD: Cell<u8> = Cell::new(0); // ERROR cannot be shared between threads safely
pub static S: u8 = 1;
pub fn assign() {
    S = 2; // ERROR cannot assign to immutable static
}
