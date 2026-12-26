// types/impl-trait: two different concrete types cannot both be the opaque return type.
pub fn bad(flag: bool) -> impl std::fmt::Display {
    if flag {
        1u8
    } else {
        "x" // ERROR if and else have incompatible types
    }
}
pub fn early(flag: bool) -> impl std::fmt::Display {
    if flag {
        return 1u8;
    }
    2u16 // ERROR mismatched types
}
pub fn not_impl() -> impl Iterator { // ERROR u8 is not an iterator
    1u8
}
