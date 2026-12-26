// macros-by-example: fragments once captured are opaque, and no rule matching is an error.
macro_rules! only_ident {
    ($i:ident) => {};
}
macro_rules! first {
    (@lit $l:literal) => {
        1
    };
    ($e:expr) => {
        first!(@lit $e)
    };
}
pub fn go() -> u8 {
    only_ident!(x);
    only_ident!(x + 1); // ERROR no rules expected this token
    first!(@lit 3)
}
