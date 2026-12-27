// types: Poll<Option<Result<Vec<u8>, io::Error>>> via Result::transpose.
use std::io;
use std::task::Poll;

pub fn step(p: Poll<Result<Option<Vec<u8>>, io::Error>>) -> Poll<Option<io::Result<Vec<u8>>>> {
    let out = p.map(Result::transpose);
//      ^ type: Poll<Option<Result<Vec<u8>, std::io::Error>>>
    let none: Option<i32> = None;
//      ^ type: Option<i32>
    let _ = none;
    out
}

pub fn unwrap_poll(p: Poll<Option<Result<i32, io::Error>>>) -> Option<i32> {
    match p {
        Poll::Ready(opt) => {
            let v = opt.map(Result::unwrap);
//              ^ type: Option<i32>
            v
        }
        Poll::Pending => None,
    }
}
