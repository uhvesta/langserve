// expressions/loop: only loop and labeled blocks take a break value, and break needs a target.
pub fn a() {
    for _ in 0..1 {
        break 1; // ERROR break with value from a for loop
    }
}
pub fn b() {
    while true {
        break 1; // ERROR break with value from a while loop
    }
}
pub fn c() {
    break; // ERROR break outside of a loop
}
pub fn d() {
    'x: {
        continue 'x; // ERROR continue pointing to a labeled block
    }
}
pub fn e() {
    let _ = || {
        loop {}
    };
    'l: loop {
        let _ = || break 'l; // ERROR break inside of a closure
    }
}
