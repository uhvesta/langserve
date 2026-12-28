// types: `IntoFuture` of what an `async` function or block gives is that itself, as with
// `tokio::time::timeout(limit, work())`.
use std::future::{Future, IntoFuture};
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct Timeout<T> {
    value: T,
}
impl<T: Future + Unpin> Future for Timeout<T> {
    type Output = Result<T::Output, u8>;
    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output> {
        Pin::new(&mut self.value).poll(cx).map(Ok)
    }
}
pub fn timeout<F: IntoFuture>(f: F) -> Timeout<F::IntoFuture> {
    Timeout { value: f.into_future() }
}
pub async fn work() -> usize {
    1
}

pub async fn waits() {
    let a = Box::pin(timeout(Box::pin(work()))).await;
//      ^ type: Result<usize, u8>
    let t = timeout(work());
    let mut v = Box::pin(t.value);
    let b = v.as_mut().await;
//      ^ type: usize
    let t = timeout(async { "x" });
    let c = t.value.await;
//      ^ type: &str
    let _ = (a, b, c);
}
