// paths: crate, super, self and leading :: in expressions, types and patterns.
pub const K: u8 = 1;
pub mod a {
    pub const K: u16 = 2;
    pub mod b {
        pub const K: u32 = 3;
        pub fn go() -> u32 {
            let x = super::super::K;
//              ^ type: u8
            let y = super::K;
//              ^ type: u16
            let z = self::K;
//              ^ type: u32
            let w = crate::a::K;
//              ^ type: u16
            let e = ::core::primitive::u32::MAX;
            u32::from(x) + u32::from(y) + z + u32::from(w) + e
        }
    }
}
pub fn too_far() -> u8 {
    super::K // ERROR too many super
}
