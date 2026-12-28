use proc_macro::TokenStream;
#[proc_macro_derive(Error)]
pub fn error(_: TokenStream) -> TokenStream {
    TokenStream::new()
}
#[proc_macro_derive(Show)]
pub fn show(_: TokenStream) -> TokenStream {
    TokenStream::new()
}
