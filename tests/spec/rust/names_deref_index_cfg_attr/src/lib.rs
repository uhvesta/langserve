// names: a `Deref<Target = Vec<T>>` wrapper with `#[cfg_attr(..., derive(...))]` must keep dereferencing during indexing (like `globset::Tokens[start..]`).
pub enum Token {
    A,
    B,
}

#[cfg_attr(feature = "extra", derive(Clone))]
pub struct Tokens(Vec<Token>);

impl std::ops::Deref for Tokens {
    type Target = Vec<Token>;
    fn deref(&self) -> &Vec<Token> {
        &self.0
    }
}

pub struct Glob {
    tokens: Tokens,
}

impl Glob {
    pub fn check(&self) -> bool {
        let start = 1;
//          ^ type: usize
        let head = &self.tokens[0];
//          ^ type: &Token
        let rest = &self.tokens[start..];
//          ^ type: &[Token]
        let _ = (head, rest);
        self.tokens[start..].is_empty()
    }
}
