// types: bare `type Item = T;` projection inside a penv bound resolves through `Q.rs_norm` var unwrapping.
pub trait ParIter {
    type Item;
}
pub trait Consumer<T> {
    fn into_val(self) -> T;
}
pub struct IntoIter<T>(pub T);
impl<T> ParIter for IntoIter<T> {
    type Item = T;
}
pub fn go<C: Consumer<<IntoIter<i32> as ParIter>::Item>>(c: C) -> i32 {
    let v = c.into_val();
//      ^ type: i32
    v
}
pub fn go_generic<T, C: Consumer<<IntoIter<T> as ParIter>::Item>>(c: C) -> T {
    let v = c.into_val();
//      ^ type: T
    v
}
