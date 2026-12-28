// keywords: `gen` is a name before the 2024 edition.
pub fn go() -> u8 {
    let gen = 1;
    gen + bad() // ERROR this function takes 1 argument
}
pub fn bad(a: u8) -> u8 {
    a
}
