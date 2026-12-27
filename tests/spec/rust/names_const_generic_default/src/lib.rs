// types: default const generic argument `const INCL: bool = false` on `Split<T, const INCL: bool = false>`.
pub struct Split<T, const INCL: bool = false>(pub T);

pub fn make(x: i32) -> Split<i32> {
    Split(x)
}

pub fn go() -> Split<i32, false> {
    let s = make(1);
//      ^ type: Split<i32>
    s
}
