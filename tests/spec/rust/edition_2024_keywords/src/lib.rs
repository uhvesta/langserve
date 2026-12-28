// keywords, 2024: gen is reserved and unsafe extern is required.
pub fn a() {
    let gen = 1; // ERROR expected identifier, found reserved keyword
}
pub fn b(r#gen: u8) -> u8 {
    r#gen + 1
}
