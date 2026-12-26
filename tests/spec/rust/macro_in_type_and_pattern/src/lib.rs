// macros: invocations in type, pattern, item and statement position.
macro_rules! ty {
    () => {
        (u8, i16)
    };
}
macro_rules! pat {
    ($a:ident) => {
        ($a, _)
    };
}
macro_rules! items {
    () => {
        pub struct Made(pub ty!());
    };
}
items!();
pub fn go(m: Made) -> u8 {
    let pat!(first) = m.0;
    let same = first;
//      ^ type: u8
    let second = m.0 .1;
//      ^ type: i16
    first + second as u8
}
