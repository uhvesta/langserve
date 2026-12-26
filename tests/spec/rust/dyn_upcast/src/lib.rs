// type-coercions, unsized coercions: dyn Sub coerces to dyn Super, never the other way.
pub trait Super {
    fn a(&self) -> u8 {
        1
    }
}
pub trait Sub: Super {
    fn b(&self) -> u8 {
        2
    }
}
pub fn up(s: &dyn Sub) -> &dyn Super {
    s
}
pub fn drop_auto(s: Box<dyn Sub + Send>) -> Box<dyn Super> {
    s
}
pub fn down(s: &dyn Super) -> &dyn Sub {
    s // ERROR mismatched types
}
