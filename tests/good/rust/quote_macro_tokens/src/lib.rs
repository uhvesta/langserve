#[macro_export]
macro_rules! quote { ($($t:tt)*) => { stringify!($($t)*) }; }
pub fn f() -> &'static str {
    quote! {
        use super::{Lite, Present};
        use ref_cast::RefCast;
        fn g() { missing(1); }
    }
}
