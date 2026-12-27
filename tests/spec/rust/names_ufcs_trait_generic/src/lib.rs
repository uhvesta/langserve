// types: path qualifiers `Arc` in `Arc::clone` and `Range` in `Range::from` infer instantiated type arguments.
use std::sync::Arc;

pub fn go() -> (Arc<i32>, std::ops::Range<usize>) {
    let a = Arc::new(1i32);
    let b = Arc::clone(&a);
//          ^ type: Arc<i32>
    let r: std::ops::Range<usize> = std::ops::Range::from(0..3);
//                                            ^ type: Range<usize>
    (b, r)
}
