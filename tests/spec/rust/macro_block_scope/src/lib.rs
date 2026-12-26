// macros-by-example: a macro defined in a block ends with the block and shadows the outer one.
macro_rules! m {
    () => {
        1u8
    };
}
pub fn go() {
    let inner = {
//      ^ type: i64
        macro_rules! m {
            () => {
                2i64
            };
        }
        m!()
    };
    let outer = m!();
//      ^ type: u8
}
