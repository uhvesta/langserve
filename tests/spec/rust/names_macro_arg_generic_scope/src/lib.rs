// names: generic parameters in adjacent macro invocations bind to their own impl header (from rayon).
macro_rules! mk_a {
    ($t:ty, impl<$($g:ident: $b:path),*>) => {
        impl<$($g: $b),*> A for $t {}
    };
}
macro_rules! mk_b {
    ($t:ty, impl<$($g:ident: $b:path),*>) => {
        impl<$($g: $b),*> B for $t {}
    };
}
pub trait A {}
pub trait B {}
pub struct S<K, V>(K, V);
mk_a!(S<K, V>, impl<K: Send, V: Send>);
mk_b!(
    S<K, V>,
//    ^ def: 19
    impl<K: Send, V: Send>
);
