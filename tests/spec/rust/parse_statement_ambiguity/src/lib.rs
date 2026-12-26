// statements: a block-like expression statement ends at its brace, so a following operator starts anew.
pub fn a(x: bool) -> i8 {
    if x {
    } else {
    }
    -1
}
pub fn b(v: &u8) -> u8 {
    match 0 {
        _ => {}
    }
    *v
}
pub fn c(x: bool) -> (u8, u8) {
    {
        let _ = x;
    }
    (1, 2)
}
pub fn d(x: bool) -> u8 {
    let a = if x { 1 } else { 2 } + 3;
//      ^ type: u8
    match x {
        true => a,
        false => 0,
    }
}
