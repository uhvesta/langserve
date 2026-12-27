// types: integer literals inside a Range argument infer usize from the callee signature (from regex).
use core::ops::Range;
pub struct Match(pub usize, pub usize, pub usize);
impl Match {
    pub fn must(pattern: usize, span: Range<usize>) -> Match {
        Match(pattern, span.start, span.end)
    }
}
pub fn go() -> Match {
    let r = 0..4;
//      ^ type: Range<usize>
    Match::must(0, r)
}
