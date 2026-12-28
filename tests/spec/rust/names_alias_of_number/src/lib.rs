// types: an alias of a number at the head of a value path stands for the number (from tokio's queue.rs).
macro_rules! cfg_has { ($($item:item)*) => { $( #[cfg(target_has_atomic = "64")] $item )* } }
macro_rules! cfg_not { ($($item:item)*) => { $( #[cfg(not(target_has_atomic = "64"))] $item )* } }
cfg_has! {
    type Short = u32;
}
cfg_not! {
    type Short = u16;
}
type Plain = i8;

pub fn f() -> u32 {
    let a = Short::MAX;
//          ^ type: u32
    let b = Plain::from_be(1);
//          ^ type: i8
    a + b as u32
}
