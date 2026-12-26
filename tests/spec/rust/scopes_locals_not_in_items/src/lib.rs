// names/scopes: local variables do not extend into item declarations.
pub fn go() -> u8 {
    let limit = 3u8;
    fn inner() -> u8 {
        limit // ERROR can't capture dynamic environment
    }
    inner() + limit
}
