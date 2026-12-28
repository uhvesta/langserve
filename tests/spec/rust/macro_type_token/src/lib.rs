// A macro call as a written type, as syn's `Token![,]` in a field: it stands for what the macro makes.
pub mod token {
    pub struct Comma;
    pub struct PathSep;
}
#[macro_export]
macro_rules! Token {
    [,] => { $crate::token::Comma };
    [::] => { $crate::token::PathSep };
}
pub struct Punctuated<T, P>(pub Vec<T>, pub Option<P>);
pub struct Path {
    pub leading_colon: Option<Token![::]>,
    pub segments: Punctuated<u8, Token![,]>,
}
pub type Comma2 = crate::Token![,];
pub fn sep(p: &Path) -> &Punctuated<u8, Token![,]> {
    &p.segments
}
pub fn go(p: Path, _c: Comma2) {
    let s = sep(&p);
//      ^ type: &Punctuated<u8, Comma>
    let c = &s.1;
//      ^ type: &Option<Comma>
    let l = &p.leading_colon;
//      ^ type: &Option<PathSep>
    let k = _c;
//      ^ type: Comma
    let _ = (c, l.is_some(), k);
}
