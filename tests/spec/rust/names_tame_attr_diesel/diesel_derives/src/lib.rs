use proc_macro::TokenStream;

#[proc_macro_attribute]
pub fn __diesel_public_if(_: TokenStream, item: TokenStream) -> TokenStream { item }
