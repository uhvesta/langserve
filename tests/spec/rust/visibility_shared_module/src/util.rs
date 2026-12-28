pub(crate) fn both() -> u8 {
    1
}
pub mod deep {
    pub struct P(pub(crate) u8, u8);
    impl P {
        pub fn new() -> P {
            P(1, 2)
        }
        fn own(&self) -> u8 {
            self.1
        }
    }
    pub fn go(p: &P) -> u8 {
        p.own()
    }
}
