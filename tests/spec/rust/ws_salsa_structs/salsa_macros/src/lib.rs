// The part of salsa 0.28 that the case needs: `new`, `x(db)` and `set_x(db)` for each field.
use proc_macro::{Delimiter, Group, Ident, TokenStream, TokenTree};

#[proc_macro_attribute]
pub fn input(_: TokenStream, item: TokenStream) -> TokenStream {
    structs(item, false)
}

#[proc_macro_attribute]
pub fn interned(_: TokenStream, item: TokenStream) -> TokenStream {
    structs(item, true)
}

/// A function that gives a reference, or what `returns(..)` says.
#[proc_macro_attribute]
pub fn tracked(args: TokenStream, item: TokenStream) -> TokenStream {
    let mode = word(&args).unwrap_or("ref".into());
    let v: Vec<TokenTree> = item.into_iter().collect();
    let arrow = v.windows(2).position(|w| w[0].to_string() == "-" && w[1].to_string() == ">").unwrap();
    let end = v.len() - 1;
    let ty: TokenStream = v[arrow + 2..end].iter().cloned().collect();
    let mut out: TokenStream = v[..arrow + 2].iter().cloned().collect();
    out.extend(code(&give(&mode, &ty.to_string())));
    // The body gives what is written, whatever callers get.
    let mut body = code(&format!("let _ = || -> {}", ty));
    body.extend([v[end].clone()]);
    body.extend(code("; loop {}"));
    out.extend([TokenTree::Group(Group::new(Delimiter::Brace, body))]);
    out
}

fn code(s: &str) -> TokenStream {
    s.parse().unwrap()
}

/// `x` in `returns(x)`.
fn word(t: &TokenStream) -> Option<String> {
    let v: Vec<TokenTree> = t.clone().into_iter().collect();
    match &v[..] {
        [TokenTree::Ident(r), TokenTree::Group(g)] if r.to_string() == "returns" => Some(g.stream().to_string()),
        _ => None,
    }
}

fn give(mode: &str, ty: &str) -> String {
    match mode {
        "copy" | "clone" => ty.into(),
        "deref" => format!("&'db <{ty} as ::core::ops::Deref>::Target"),
        "as_ref" => format!("Option<&'db {}>", ty.replacen("Option", "", 1).trim().trim_start_matches('<').trim_end_matches('>')),
        _ => format!("&'db {ty}"),
    }
}

fn structs(item: TokenStream, interned: bool) -> TokenStream {
    let v: Vec<TokenTree> = item.into_iter().collect();
    let at = v.iter().position(|t| t.to_string() == "struct").unwrap();
    let TokenTree::Ident(name) = &v[at + 1] else { panic!() };
    let Some(TokenTree::Group(body)) = v.last() else { panic!() };
    let mut inner = TokenStream::new();
    let mut params = String::new();
    let mut tys = String::new();
    let f: Vec<TokenTree> = body.stream().into_iter().collect();
    for (n, part) in f.split(|t| t.to_string() == ",").filter(|p| !p.is_empty()).enumerate() {
        let mut mode = String::from("ref");
        for t in part {
            if let TokenTree::Group(g) = t {
                mode = word(&g.stream()).unwrap_or(mode);
            }
        }
        let c = part.iter().position(|t| t.to_string() == ":").unwrap();
        let TokenTree::Ident(field) = &part[c - 1] else { panic!() };
        let ty = part[c + 1..].iter().cloned().collect::<TokenStream>().to_string();
        inner.extend(code("pub fn"));
        inner.extend([TokenTree::Ident(field.clone())]);
        inner.extend(code(&format!("<'db, D: ?Sized + ::salsa::Database>(self, db: &'db D) -> {} {{ loop {{}} }}", give(&mode, &ty))));
        if interned {
            tys += &format!(", T{n}: ::salsa::plumbing::interned::Lookup<{ty}>");
            params += &format!(", {field}: T{n}");
        } else {
            params += &format!(", {field}: {ty}");
            inner.extend(code("pub fn"));
            inner.extend([TokenTree::Ident(Ident::new(&format!("set_{field}"), field.span()))]);
            inner.extend(code(&format!("<'db, D: ?Sized + ::salsa::Database>(self, db: &'db mut D) -> impl ::salsa::Setter<FieldTy = {ty}> {{ ::salsa::Slot::<{ty}>(loop {{}}) }}")));
        }
    }
    inner.extend(code("pub fn"));
    inner.extend([TokenTree::Ident(Ident::new("new", name.span()))]);
    inner.extend(code(&format!("<D: ?Sized + ::salsa::Database{tys}>(db: &D{params}) -> Self {{ {name}(0) }}")));
    let mut out = code(&format!("#[derive(Copy, Clone, PartialEq, Eq, Hash)] pub struct {name}(u32); impl {name}"));
    out.extend([TokenTree::Group(Group::new(Delimiter::Brace, inner))]);
    out
}
