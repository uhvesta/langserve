// items/generics: type parameter defaults apply in types, not to expression inference.
pub struct W<T = u8, U = Vec<T>> {
    pub a: T,
    pub b: U,
}
pub fn go(x: W, y: W<i64>, z: W<i64, bool>) {
    let xb = x.b;
//      ^ type: Vec<u8>
    let yb = y.b;
//      ^ type: Vec<i64>
    let za = z.a;
//      ^ type: i64
    let w = W { a: 'c', b: 1.5 };
//      ^ type: W<char, f64>
}
