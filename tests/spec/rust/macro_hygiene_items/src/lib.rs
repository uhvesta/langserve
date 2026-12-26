// macros-by-example, hygiene: items are not hygienic, so a macro-made function is callable.
macro_rules! make {
    ($name:ident : $t:ty = $v:expr) => {
        pub fn $name() -> $t {
            $v
        }
    };
}
macro_rules! fixed {
    () => {
        pub fn fixed_name() -> u32 {
            5
        }
    };
}
make!(width: u16 = 4);
fixed!();
pub fn go() {
    let a = width();
//      ^ type: u16
    let b = fixed_name();
//      ^ type: u32
}
