// expressions/closure: argument count and types must fit the Fn bound.
pub fn two(f: impl Fn(u8, u8)) {
    f(1, 2);
}
pub fn go() {
    two(|_, _| {});
    two(|_| {}); // ERROR closure takes 1 argument but 2 are expected
    two(|_: u8, _: u16| {}); // ERROR type mismatch in closure arguments
}
