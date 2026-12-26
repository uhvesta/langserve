// items/structs: tuple structs are functions, unit structs are values, both pattern-match.
pub struct T(pub u8, pub u16);
pub struct U;
pub fn go() {
    let f = T;
    let t = f(1, 2);
//      ^ type: T
    let v: Vec<T> = [(1u8, 2u16)].into_iter().map(|(a, b)| T(a, b)).collect();
    let n = t.1;
//      ^ type: u16
    let T(a, _) = t;
//        ^ type: u8
    let u = U;
//      ^ type: U
    let z = T { 0: 1, 1: 2 };
//      ^ type: T
}
pub fn bad() {
    U(); // ERROR expected function
}
