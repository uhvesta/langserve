// items/type-aliases: aliases expand with their arguments, and a tuple struct alias has no constructor.
pub type Res<T> = Result<T, String>;
pub type Pair = (u8, u8);
pub struct S(pub u8);
pub type A = S;
pub struct N {
    pub v: u8,
}
pub type M = N;
pub fn go() -> Res<u8> {
    let r: Res<i8> = Ok(1);
//      ^ type: Result<i8, String>
    let m = M { v: 1 };
//      ^ type: N
    let p: Pair = (m.v, 2);
    Ok(p.0)
}
pub fn bad() {
    let a = A(1); // ERROR expected function, found type alias
}
