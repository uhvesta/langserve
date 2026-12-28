// types: a function written in a macro's call is what the macro makes of it, not as it stands there (from syn's return_impl_trait and rure's ffi_fn).
macro_rules! return_impl_trait {
    ($(#[$attr:meta])* $vis:vis fn $name:ident $args:tt -> $impl_trait:ty [$concrete:ty] $body:block) => {
        #[cfg(not(docsrs))]
        $(#[$attr])*
        $vis fn $name $args -> $concrete $body

        #[cfg(docsrs)]
        $(#[$attr])*
        $vis fn $name $args -> $impl_trait $body
    };
}

macro_rules! ffi_fn {
    (fn $name:ident($($arg:ident: $ty:ty),*) -> $ret:ty $body:block) => {
        pub extern "C" fn $name($($arg: $ty),*) -> $ret $body
    };
}

macro_rules! as_it_is {
    ($($item:item)*) => { $($item)* };
}

pub struct Params(u8);

impl Iterator for Params {
    type Item = u8;
    fn next(&mut self) -> Option<u8> {
        None
    }
}

pub struct Generics;

impl Generics {
    return_impl_trait! {
        /// The parameters.
        pub fn params(&self) -> impl Iterator<Item = u8> [Params] {
            Params(1)
        }
    }

    as_it_is! {
        pub fn count(&self) -> usize { 1 }
    }
}

return_impl_trait! {
    pub fn all() -> impl Iterator<Item = u8> [Params] {
        Params(2)
    }
}

ffi_fn! {
    fn first(a: u8) -> u8 { a }
}

pub fn f(g: &Generics) -> usize {
    let a = g.params();
//      ^ type: Params
    let b = all();
//      ^ type: Params
    let c = first;
//      ^ type: extern "C" fn(u8) -> u8 {first}
    let n = g.count();
//      ^ type: usize
    n + usize::from(a.0 + b.0 + c(1))
}
