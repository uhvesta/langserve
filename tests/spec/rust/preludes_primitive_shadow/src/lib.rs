// names/preludes: a user type or module may take a primitive's name.
pub mod m {
    #[allow(non_camel_case_types)]
    pub struct u8(pub i64);
    pub fn go() -> i64 {
        let v = u8(300);
        let w: core::primitive::u8 = 200;
        v.0 + i64::from(w)
    }
}
pub mod str {
    pub fn len() -> usize {
        0
    }
}
pub fn go(s: &str) -> usize {
    let a = str::len();
    a + str::len(s) // ERROR module function takes no argument
}
