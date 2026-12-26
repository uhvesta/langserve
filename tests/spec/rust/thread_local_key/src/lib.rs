// std thread_local: what the macro declares are keys to the values, also inside a body.
use std::cell::Cell;
thread_local! {
    static OUTER: Cell<u8> = const { Cell::new(1) };
}
pub fn go() -> u8 {
    thread_local! {
        static INNER: Cell<bool> = Cell::new(false);
    }
    let a = OUTER.with(|c| c.get());
    let b = INNER.with(|c| c.get());
    let _x = (a, b);
//            ^ type: u8
//               ^ type: bool
    a
}
