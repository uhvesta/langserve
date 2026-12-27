// types: stdlib types (`Vec`, `String`, `Result`, `Option`) resolve cleanly against real stdlib sources.
pub fn demo(xs: Vec<i32>) -> Option<usize> {
    let n = xs.len();
//      ^ type: usize
    let s = String::from("hi");
//      ^ type: String
    let _ = s;
    let r: Result<usize, ()> = Ok(n);
//      ^ type: Result<usize, ()>
    let out = r.ok();
//      ^ type: Option<usize>
    out
}
