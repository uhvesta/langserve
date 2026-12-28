// An attribute's macro makes an item of the name it is given.
mod error;
// Of the same name, but no attribute.
macro_rules! ext {
    ($a:expr) => {
        $a
    };
}
use error::NumExt;
use error::Other; // ERROR nothing is called so there
pub fn f(n: u8) -> u8 {
    ext!(n.twice())
}
