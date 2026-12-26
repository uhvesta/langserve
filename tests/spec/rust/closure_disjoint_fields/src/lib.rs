// types/closure, 2021 capture: a closure captures the field it uses, not the whole struct.
pub struct P {
    pub a: String,
    pub b: String,
}
pub fn go(mut p: P) -> usize {
    let mut add = || p.a.push('x');
    let n = p.b.len();
    add();
    let take = move || p.b;
    let m = p.a.len();
    n + m + take().len()
}
