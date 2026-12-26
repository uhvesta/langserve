// expressions/operator, question mark: the function's return type must accept the residual.
pub struct E;
pub fn a(s: &str) -> Result<u8, E> {
    Ok(s.parse::<u8>()?) // ERROR cannot convert the error
}
pub fn b(o: Option<u8>) -> Result<u8, ()> {
    Ok(o?) // ERROR ? on an Option in a function returning Result
}
pub fn c(o: Option<u8>) -> u8 {
    o? // ERROR ? in a function that returns u8
}
pub fn d(x: u8) -> Option<u8> {
    Some(x?) // ERROR ? applied to u8
}
