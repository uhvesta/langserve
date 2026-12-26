// macros-by-example, hygiene: a macro body sees locals in scope at its definition, not at its use.
pub fn go() {
    let x = 1u8;
    macro_rules! get {
        () => {
            x
        };
    }
    let x = "shadow";
    let got = get!();
//      ^ type: u8
    let now = x;
//      ^ type: &str
}
pub fn bad() {
    macro_rules! get_y {
        () => {
            y // ERROR cannot find value
        };
    }
    let y = 1;
    let _ = get_y!();
}
