// lifetime-elision: a lone input lifetime or &self gives the output its lifetime.
pub struct S<'a> {
    pub s: &'a str,
}
impl<'a> S<'a> {
    pub fn get(&self, _other: &str) -> &str {
        self.s
    }
    pub fn whole(&self) -> &'a str {
        self.s
    }
}
pub fn first(v: &[u8]) -> &u8 {
    &v[0]
}
pub fn two(a: &str, b: &str) -> &str { // ERROR missing lifetime specifier
    a
}
pub fn none() -> &str { // ERROR missing lifetime specifier
    ""
}
