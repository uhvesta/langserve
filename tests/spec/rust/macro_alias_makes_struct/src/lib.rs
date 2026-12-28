// `opaque! { pub type X<S> = ..; }` reads as an alias, but the macro makes a struct of it.
pub struct Ext<S>(S);
macro_rules! opaque {
    (pub type $name:ident<$param:ident> = $actual:ty;) => {
        pub struct $name<$param> {
            future: $actual,
        }
        impl<$param> $name<$param> {
            pub(crate) fn new(future: $actual) -> Self {
                Self { future }
            }
        }
    };
}
macro_rules! same {
    ($i:item) => {
        $i
    };
}
opaque! { pub type One<S> = Option<Ext<S>>; }
opaque! { pub type Two<S> = Option<S>; }
same! { pub type Three = Option<u8>; }
pub fn f<S>(s: S) -> One<S> {
    One::new(Some(Ext(s)))
}
pub fn g<S>(s: S) -> Two<S> {
    let w = Two::new(Some(s));
    //  ^ type: Two<S>
    w
}
pub fn h(t: Three) -> bool {
    let u = t.is_some();
    //  ^ type: bool
    u
}
