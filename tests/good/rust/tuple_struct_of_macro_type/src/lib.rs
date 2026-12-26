macro_rules! make {
    ($(struct $n:ident;)*) => { $(pub struct $n { pub span: u32 }
        #[allow(non_snake_case)]
        pub fn $n(span: u32) -> $n { $n { span } })* };
}
make! { struct Paren; struct Brace; }
pub fn f(s: u32) -> (Paren, Brace) { (Paren(s), Brace(s)) }
