// names: deferred scalar arithmetic on closure parameters (`off + prefix_len`) unifies integer literals with the settled concrete integer type before defaulting `R_IVAR` to `i32`.
pub fn check(x: usize) -> usize {
    let f = |a, b| a + b;
//           ^ type: usize
//              ^ type: usize
    let g = |prefix_len, off| off + prefix_len;
//           ^ type: usize
//                       ^ type: usize
    let _ = g(1, x);
    f(1, x)
}
