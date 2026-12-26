// expressions/block: a block with a trailing semicolon is unit unless it diverges.
pub fn go() -> u8 {
    let a = {
        1u8;
    };
    let b = unsafe { 2u8 };
//      ^ type: u8
    let c: u8 = {
        return b;
    };
}
pub fn bad() {
    let x: u8 = { // ERROR mismatched types
        1u8;
    };
}
