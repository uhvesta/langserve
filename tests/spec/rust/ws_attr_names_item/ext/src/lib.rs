use proc_macro::TokenStream;
#[proc_macro_attribute]
pub fn ext(args: TokenStream, item: TokenStream) -> TokenStream {
    let name = args.into_iter().last().unwrap();
    let mut out: TokenStream = format!("pub trait {name} {{ fn twice(&self) -> u8; }} impl {name} for u8 {{ fn twice(&self) -> u8 {{ 2 * *self }} }}").parse().unwrap();
    let _ = &mut out;
    let _ = item;
    out
}
