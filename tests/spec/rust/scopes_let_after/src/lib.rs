// names/scopes: a let binding starts after the statement, so its initializer sees the older name.
pub fn x() -> u16 {
    3
}
pub fn go() -> u16 {
    let x = x();
//          ^ def: 2
//      ^ type: u16
    let x = (x, x);
//      ^ type: (u16, u16)
    let y = {
//      ^ type: usize
        let x = "inner";
        x.len()
    };
    x.0 + y as u16
//  ^ def: 9
}
