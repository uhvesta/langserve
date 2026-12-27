// macros: std::task::ready! and core::task::ready! preserve inner Poll::Ready type (from tokio coop).
use core::task::{ready, Poll};

pub fn unwrap_ready(p: Poll<i32>, q: Poll<bool>) -> Poll<(i32, bool)> {
    let a = ready!(p);
    //  ^ type: i32
    let b = core::task::ready!(q);
    //  ^ type: bool
    Poll::Ready((a, b))
}
