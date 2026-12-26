// macros-by-example: textual scope runs from the definition onward, and the last definition wins.
pub fn early() -> u8 {
    later!() // ERROR macro used before its textual definition
}
macro_rules! later {
    () => {
        1u8
    };
}
pub mod child {
    pub fn go() -> u8 {
        later!()
    }
}
macro_rules! later {
    () => {
        2u16
    };
}
pub fn after() {
    let v = later!();
//      ^ type: u16
}
