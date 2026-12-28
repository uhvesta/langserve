use proc_macro::{Delimiter, Group, Ident, Punct, Spacing, Span, TokenStream, TokenTree};

// For `#[arg(long)]` it writes `const _: () = { clap::Arg::long; };`, as clap calls the method.
#[proc_macro_derive(Parser, attributes(arg, command))]
pub fn derive_parser(input: TokenStream) -> TokenStream {
    let mut out = TokenStream::new();
    find(input, &mut out);
    out
}

fn find(input: TokenStream, out: &mut TokenStream) {
    for t in input {
        let TokenTree::Group(g) = t else { continue };
        let inner: Vec<TokenTree> = g.stream().into_iter().collect();
        if let [TokenTree::Ident(name), TokenTree::Group(args)] = &inner[..] {
            let own = if name.to_string() == "arg" { "Arg" } else { "Command" };
            let mut first = true;
            for a in args.stream() {
                if let (true, TokenTree::Ident(m)) = (first, &a) {
                    let body: TokenStream = format!("clap::{own}::").parse().unwrap();
                    let mut body: Vec<TokenTree> = body.into_iter().collect();
                    body.push(TokenTree::Ident(m.clone()));
                    body.push(TokenTree::Punct(Punct::new(';', Spacing::Alone)));
                    out.extend("const _: () =".parse::<TokenStream>().unwrap());
                    out.extend([TokenTree::Group(Group::new(Delimiter::Brace, body.into_iter().collect()))]);
                    out.extend([TokenTree::Punct(Punct::new(';', Spacing::Alone))]);
                }
                first = matches!(&a, TokenTree::Punct(p) if p.as_char() == ',');
            }
            let _ = Ident::new("x", Span::call_site());
        } else {
            find(g.stream(), out);
        }
    }
}
