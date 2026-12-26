// expressions/operator, question mark: the error is converted with From, the value unwrapped.
use std::num::ParseIntError;
#[derive(Debug)]
pub enum E {
    Parse(ParseIntError),
    Empty,
}
impl From<ParseIntError> for E {
    fn from(e: ParseIntError) -> E {
        E::Parse(e)
    }
}
pub fn go(s: &str) -> Result<u32, E> {
    let first = s.chars().next().ok_or(E::Empty)?;
//      ^ type: char
    let n = s.parse::<u32>()?;
//      ^ type: u32
    Ok(n + u32::from(first))
}
pub fn opt(v: &[Option<u8>]) -> Option<u8> {
    let a = v.first()?.as_ref()?;
//      ^ type: &u8
    Some(*a)
}
pub fn boxed(s: &str) -> Result<i8, Box<dyn std::error::Error>> {
    Ok(s.parse()?)
}
