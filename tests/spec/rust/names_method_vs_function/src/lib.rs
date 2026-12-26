// names: methods and associated items are not in scope by their bare names.
pub struct S;
impl S {
    pub fn helper() -> u8 {
        1
    }
    pub const K: u8 = 2;
    pub fn a() -> u8 {
        Self::helper() + Self::K
    }
    pub fn b() -> u8 {
        helper() // ERROR cannot find function
    }
    pub fn c() -> u8 {
        K // ERROR cannot find value
    }
}
