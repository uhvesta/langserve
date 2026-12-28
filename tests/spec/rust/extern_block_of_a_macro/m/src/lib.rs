use proc_macro::TokenStream;

/// Makes a safe function without parameters of each in the block, as diesel and wasm-bindgen do.
#[proc_macro_attribute]
pub fn declare(_: TokenStream, _: TokenStream) -> TokenStream {
    "pub fn database<A, B>(a: A, _: B) -> A { a }".parse().unwrap()
}
