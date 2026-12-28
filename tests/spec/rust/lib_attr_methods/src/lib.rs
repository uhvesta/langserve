// The methods of `proc_macro` carry `#[stable(..)]`, which changes nothing about them.
extern crate proc_macro;
use proc_macro::{TokenStream, TokenTree};

pub fn first(input: TokenStream) -> TokenStream {
    let empty = input.is_empty();
//      ^ type: bool
    let next = input.into_iter().next();
//      ^ type: Option<TokenTree>
    if let Some(TokenTree::Group(g)) = next {
        let inner = g.stream();
//          ^ type: TokenStream
        let count = inner.into_iter().count();
//          ^ type: usize
        let _ = (count, empty);
    }
    TokenStream::new()
}
