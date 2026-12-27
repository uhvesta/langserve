pub trait Stream {
    type Item;
}

pub trait FusedStream: Stream {}

pub struct Iter<T>(T);
impl<T> Stream for Iter<T> { type Item = T; }
impl<T> FusedStream for Iter<T> {}

pub fn fused_iter<T>(x: T) -> impl FusedStream<Item = T> {
    Iter(x)
}

pub fn check() {
    let s = fused_iter(1_i32);
//      ^ type: impl FusedStream + Stream<Item = i32>
    let _ = s;
}
