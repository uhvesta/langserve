use proc_macro::TokenStream;

#[proc_macro_derive(Shape, attributes(shape))]
pub fn derive_shape(_input: TokenStream) -> TokenStream {
    TokenStream::new()
}
