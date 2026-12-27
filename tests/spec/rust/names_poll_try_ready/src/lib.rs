use std::task::{ready, Poll};

pub fn poll_opt_res(p: Poll<Option<Result<Vec<u8>, ()>>>) -> Poll<Option<Result<usize, ()>>> {
    if let Some(chunk) = ready!(p?) {
//              ^ type: Vec<u8>
        return Poll::Ready(Some(Ok(chunk.len())));
    }
    Poll::Ready(None)
}

pub fn poll_res(p: Poll<Result<String, ()>>) -> Poll<Result<usize, ()>> {
    let s = ready!(p?);
//      ^ type: String
    Poll::Ready(Ok(s.len()))
}
