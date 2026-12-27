// names: `pub(crate) use quote_ as quote;` in a submodule resolves `use crate::quote::quote;` (from rust-analyzer syntax).
mod quote;
use crate::quote::quote;
//                ^ def: quote.rs:1

pub fn go() -> i32 {
    quote!(1)
}
