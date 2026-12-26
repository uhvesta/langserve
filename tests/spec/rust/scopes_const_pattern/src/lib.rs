// names/scopes: a constant name in a pattern compares, any other name binds.
pub const ZERO: u8 = 0;
pub fn go(x: u8, y: (u8, u8)) -> u8 {
    let a = match x {
        ZERO => 1,
        other => other,
//               ^ def: 6
    };
    let ZERO = y.0 else {
        return a;
    };
    match y {
        (ZERO, n) => n,
        (n, ZERO) => n,
        (m, _) => m,
    }
}
