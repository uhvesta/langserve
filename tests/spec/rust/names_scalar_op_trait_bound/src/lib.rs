// Mirrors cgmath's `BaseNum` blanket impl (`rayon-demo/src/nbody/nbody.rs`):
// `f64: AddAssign + SubAssign + MulAssign + DivAssign + RemAssign + PartialOrd`
// must prove `k = 1` (not ambiguous `k = 2`), so blanket `impl<T: ...> BaseNum for T`
// proves `f64: BaseNum` cleanly even when multiple `Sub` impls exist.

use core::ops::{AddAssign, DivAssign, MulAssign, RemAssign, Sub, SubAssign};

pub trait BaseNum:
    Copy + Clone + PartialOrd + AddAssign + SubAssign + MulAssign + DivAssign + RemAssign
{
}

impl<T> BaseNum for T where
    T: Copy + Clone + PartialOrd + AddAssign + SubAssign + MulAssign + DivAssign + RemAssign
{
}

pub struct Vec3<S>(pub S);
pub struct Pt3<S>(pub S);

impl<S: BaseNum> Sub<Vec3<S>> for Pt3<S> {
    type Output = Pt3<S>;
    fn sub(self, _rhs: Vec3<S>) -> Pt3<S> {
        self
    }
}

impl<S: BaseNum> Sub<Pt3<S>> for Pt3<S> {
    type Output = Vec3<S>;
    fn sub(self, _rhs: Pt3<S>) -> Vec3<S> {
        Vec3(self.0)
    }
}

pub trait CheckBN {
    type Out;
}
impl<T: BaseNum> CheckBN for T {
    type Out = i32;
}

pub fn test(a: Pt3<f64>, b: Pt3<f64>, x: <f64 as CheckBN>::Out) {
    let dir = a - b;
//      ^ type: Vec3<f64>
    let y = x;
//      ^ type: i32
    let _ = (dir, y);
}
