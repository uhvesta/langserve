use core::future::Future;
use core::pin::Pin;
use core::task::{Context, Poll};

pub trait Stream {
    type Item;
}

pub struct Next<'a, St: ?Sized> {
    stream: &'a mut St,
}

impl<St: ?Sized + Stream + Unpin> Future for Next<'_, St> {
    type Output = Option<St::Item>;
    fn poll(self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<Self::Output> {
        todo!()
    }
}

pub trait StreamExt: Stream {
    fn next(&mut self) -> Next<'_, Self>
    where
        Self: Unpin,
    {
        Next { stream: self }
    }
}
impl<T: ?Sized + Stream> StreamExt for T {}

pub struct Empty<T>(core::marker::PhantomData<T>);
impl<T> Unpin for Empty<T> {}
impl<T> Stream for Empty<T> {
    type Item = T;
}

// An unresolved impl for another type must not poison a concrete impl by coherence.
#[cfg(target_os = "none")]
pub struct Other;
#[cfg(not(target_os = "none"))]
macro_rules! mk_other { () => { pub struct Other; } }
#[cfg(not(target_os = "none"))]
mk_other!();
impl Stream for Other {
    type Item = ();
}

pub async fn check(mut s: Empty<i32>) {
    let x = s.next().await;
//      ^ type: Option<i32>
    assert_eq!(s.next().await, None);
//                             ^ type: Option<i32>
    let _ = x;
}
