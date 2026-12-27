// types: associated type projections preserve generic trait arguments (from rayon).
pub trait ParIter {
    type Item;
}
pub trait Consumer<T> {
    type Result;
}
pub fn drive<I: ParIter, C: Consumer<I::Item>>(c: C) -> C::Result {
    let r = drive_inner::<I, C>(c);
//      ^ type: <C as Consumer<<I as ParIter>::Item>>::Result
    r
}
pub fn drive_inner<I: ParIter, C: Consumer<I::Item>>(_c: C) -> C::Result {
    loop {}
}
