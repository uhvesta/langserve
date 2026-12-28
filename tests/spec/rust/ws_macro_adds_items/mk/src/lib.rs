// A derive that writes a module beside the type, and an attribute that makes ordinary functions of foreign ones.
use proc_macro::TokenStream;

#[proc_macro_derive(Multi)]
pub fn derive_multi(_input: TokenStream) -> TokenStream {
    "mod multi_impl { pub struct Backend; }".parse().unwrap()
}

#[proc_macro_attribute]
pub fn sql(_attr: TokenStream, _item: TokenStream) -> TokenStream {
    "pub fn lower<T>(t: T) -> Lower<T> { Lower(t) }".parse().unwrap()
}
