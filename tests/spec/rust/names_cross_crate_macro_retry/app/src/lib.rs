// names: a cross-crate `macro_rules!` call whose defining file is fetched on round 1 must be re-checked on round 2 (not skipped via `q.rs.done`).
use core::task::Poll;
use macs::{my_ready, my_ready_eq};

#[derive(Debug, PartialEq)]
pub struct Elapsed;

pub fn check(p1: Poll<Option<Result<i32, Elapsed>>>, p2: Poll<Option<Result<i32, Elapsed>>>) {
    let v = my_ready!(p1);
//      ^ type: Option<Result<i32, Elapsed>>
    let _ = v;
    my_ready_eq!(p2, Some(Ok(1)));
//                   ^ type: fn(Result<i32, Elapsed>) -> Option<Result<i32, Elapsed>> {Some}
//                        ^ type: fn(i32) -> Result<i32, Elapsed> {Ok}
}
