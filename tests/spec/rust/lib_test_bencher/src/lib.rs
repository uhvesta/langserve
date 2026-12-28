// types: the library's own `test` crate is read like any other: its types have their methods (from rayon's benches).
#![feature(test)]
extern crate test;
use test::Bencher;

pub fn run(b: &mut Bencher) {
    let r = b.bench(|_| Ok(()));
//      ^ type: Result<Option<Summary>, String>
    let _ = r;
    let n = b.iter(|| 1);
//      ^ type: ()
    n
}
