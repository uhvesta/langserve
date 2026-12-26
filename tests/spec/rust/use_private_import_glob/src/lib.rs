// items/use-declarations: a private import is visible to child modules through super::*.
pub mod outer {
    mod hidden {
        pub fn value() -> u8 {
            9
        }
    }
    use hidden::value;
    pub mod child {
        use super::*;
        pub fn go() -> u8 {
            value() + hidden::value()
        }
    }
}
pub fn bad() -> u8 {
    outer::value() // ERROR private import
}
