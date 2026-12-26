// visibility-and-privacy: a tuple constructor is as visible as its least visible field.
pub mod m {
    pub struct P(pub u8, u8);
    impl P {
        pub fn new() -> Self {
            P(1, 2)
        }
    }
    pub struct Q(pub u8, pub u8);
}
pub fn ok() -> u8 {
    let p = m::P::new();
//      ^ type: P
    let q = m::Q(1, 2);
    p.0 + q.1
}
pub fn bad() -> m::P {
    m::P(1, 2) // ERROR private tuple struct constructor
}
pub fn bad_field(p: m::P) -> u8 {
    p.1 // ERROR private field
}
