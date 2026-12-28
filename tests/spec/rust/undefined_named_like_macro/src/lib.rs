// names: a macro of that name does not make a variable or a function of it.
#[macro_export]
macro_rules! stream {
    () => {
        1u8
    };
}
pub mod m {}
pub fn go() -> u8 {
    let kept = stream!();
    let stream = 2u8;
    assert!(stream > 1);
    kept + stream + crate::stream!()
}
pub fn bad() {
    let other = 1u8;
    assert!(stream > other); // ERROR cannot find value
    let _ = m::stream; // ERROR cannot find value in module
}
