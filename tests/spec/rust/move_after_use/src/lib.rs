// ownership, variables: a move ends the variable until it is assigned again; Copy types never move.
pub fn eat(_: String) {}
pub fn ok(mut s: String, n: u8, r: &str) {
    eat(s);
    s = String::from(r);
    eat(s);
    let a = n;
    let b = n;
    let c = r;
    let d = r;
}
pub fn bad(s: String) {
    eat(s);
    eat(s); // ERROR use of moved value
}
pub fn in_loop(s: String) {
    for _ in 0..2 {
        eat(s); // ERROR value moved in previous iteration
    }
}
pub fn branch(s: String, c: bool) {
    if c {
        eat(s);
    }
    let n = s.len(); // ERROR borrow of moved value
}
