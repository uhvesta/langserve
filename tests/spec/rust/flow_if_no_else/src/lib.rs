// expressions/if: an if without else has type (), even when the block ends in a value.
pub fn ok(x: u8) {
    if x > 0 {
        x.max(1);
    }
}
pub fn bad(x: u8) -> u8 {
    if x > 0 { // ERROR if may be missing an else clause
        x
    }
}
