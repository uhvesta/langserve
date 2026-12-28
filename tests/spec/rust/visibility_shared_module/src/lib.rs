// visibility-and-privacy: a file that is a module of several crates is private to none of them.
pub mod util;
mod inner {
    pub fn f() {}
}
pub(crate) fn hidden() {}
#[macro_export]
macro_rules! both {
    () => {};
}
mod both {
    pub fn f() {}
}
pub fn go() {
    inner::f();
    hidden();
    crate::both!();
    both::f();
}
