// Mirrors cgmath-0.18.0 (edition 2015): `use` paths in submodules start at crate root,
// both for named imports (`use num::BaseNum;`) and glob imports (`use structure::*;`).
use num::BaseNum;
use structure::*;

pub struct Pt<S>(pub S);

impl<S: BaseNum> Metric for Pt<S> {
    fn mag(&self) -> f64 {
        1.0
    }
}

pub fn check(p: Pt<f64>) {
    let m = p.mag();
//      ^ type: f64
    let _ = m;
}
