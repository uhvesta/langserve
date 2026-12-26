// macros-by-example, hygiene: locals in a macro body and at the call site do not see each other.
macro_rules! declare {
    () => {
        let hidden = 1u8;
        let _ = hidden;
    };
}
macro_rules! declare_named {
    ($n:ident) => {
        let $n = 2u16;
    };
}
pub fn ok() {
    declare_named!(mine);
    let v = mine;
//      ^ type: u16
}
pub fn bad() -> u8 {
    declare!();
    hidden // ERROR cannot find value
}
