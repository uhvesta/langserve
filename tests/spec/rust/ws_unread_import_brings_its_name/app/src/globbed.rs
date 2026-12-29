// A glob may bring anything.
use super::made::*;
pub fn f(n: u8) -> (Made, Option<u8>) {
    (Made, n.next().copied())
}
