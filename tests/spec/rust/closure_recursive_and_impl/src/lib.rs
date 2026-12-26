// types/closure, types/impl-trait: a returned closure needs move and can be generic over captures.
pub fn adder(n: u8) -> impl Fn(u8) -> u8 {
    move |x| x + n
}
pub fn boxed(n: u8) -> Box<dyn FnMut() -> u8> {
    let mut c = n;
    Box::new(move || {
        c += 1;
        c
    })
}
pub fn go() {
    let a = adder(1)(2);
//      ^ type: u8
    let mut b = boxed(3);
    let c = b();
//      ^ type: u8
}
pub fn bad(n: u8) -> impl Fn() -> u8 {
    || n // ERROR closure may outlive the current function
}
