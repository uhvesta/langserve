use proc_macro::{TokenStream, TokenTree};

/// Runs the async function to its end, as a runtime's `main` does.
#[proc_macro_attribute]
pub fn main(_: TokenStream, item: TokenStream) -> TokenStream {
    let mut all: Vec<TokenTree> = item.into_iter().collect();
    let body = all.pop().unwrap();
    let head: TokenStream = all.into_iter().filter(|t| t.to_string() != "async").collect();
    format!(
        "{head} {{ let mut f = ::std::pin::pin!(async move {body}); let mut c = ::std::task::Context::from_waker(::std::task::Waker::noop()); loop {{ if let ::std::task::Poll::Ready(v) = ::std::future::Future::poll(f.as_mut(), &mut c) {{ return v; }} }} }}"
    )
    .parse()
    .unwrap()
}
