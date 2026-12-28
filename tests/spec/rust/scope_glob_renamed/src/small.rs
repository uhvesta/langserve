// Fewer declarations than the files its glob goes through.
use crate::kinds::prelude::*;
pub fn k(b: Gong) {
    let c = b.toll();
    let _: () = c; // ERROR
}
