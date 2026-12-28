use proc_macro::TokenStream;
#[proc_macro]
pub fn make(_: TokenStream) -> TokenStream {
    "pub struct Made; pub use other::Tokens as _;".parse().unwrap()
}
#[proc_macro]
pub fn mark(what: TokenStream) -> TokenStream {
    format!("impl {what} for u16 {{}}").parse().unwrap()
}
