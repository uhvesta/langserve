#[derive(Clone, Copy)]
pub struct Cursor(u32);
pub struct Buf { c: Cursor }
pub trait Token { fn peek(c: Cursor) -> bool; fn display() -> &'static str; }
pub trait Peek { type Token: Token; }
fn peek_impl(b: &Buf, peek: fn(Cursor) -> bool, display: fn() -> &'static str) -> bool { peek(b.c) && display().len() > 0 }
impl Buf {
    pub fn peek<T: Peek>(&self, token: T) -> bool {
        let _ = token;
        peek_impl(self, T::Token::peek, T::Token::display)
    }
    pub fn cursor(&self) -> Cursor { self.c }
    pub fn peek1<T: Peek>(&self, _t: T) -> bool { T::Token::peek(self.cursor()) }
}
