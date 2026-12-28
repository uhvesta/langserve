use proc_macro::TokenStream;
#[proc_macro_derive(Deref)]
pub fn deref(_: TokenStream) -> TokenStream {
    "impl std::ops::Deref for Nested { type Target = Top; fn deref(&self) -> &Top { &self.0 } }".parse().unwrap()
}
