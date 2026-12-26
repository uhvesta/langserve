// macros-by-example: repetitions with separators, counting by recursion, and nested groups.
macro_rules! count {
    () => {
        0usize
    };
    ($head:tt $($tail:tt)*) => {
        1usize + count!($($tail)*)
    };
}
macro_rules! table {
    ($($name:ident => [$($v:expr),*]);+ $(;)?) => {
        $(pub const $name: [u8; count!($($v)*)] = [$($v),*];)+
    };
}
table!(A => [1, 2, 3]; B => []; C => [4]);
pub fn go() -> u8 {
    let a: [u8; 3] = A;
    let b: [u8; 0] = B;
    a[0] + C[0] + b.len() as u8
}
pub fn bad() -> [u8; 2] {
    A // ERROR mismatched types
}
