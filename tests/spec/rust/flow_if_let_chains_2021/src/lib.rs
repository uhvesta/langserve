// expressions/if: let chains are not allowed before the 2024 edition.
pub fn go(a: Option<u8>) {
    if let Some(n) = a && n > 0 {} // ERROR let chains are only allowed in Rust 2024
}
