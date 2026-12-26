// expressions/operator: operators call std::ops traits, with Output deciding the result type.
use std::ops::{Add, AddAssign, Neg, Not};
#[derive(Clone, Copy)]
pub struct M(pub i32);
impl Add for M {
    type Output = M;
    fn add(self, o: M) -> M {
        M(self.0 + o.0)
    }
}
impl Add<i32> for M {
    type Output = i64;
    fn add(self, o: i32) -> i64 {
        (self.0 + o) as i64
    }
}
impl AddAssign<u8> for M {
    fn add_assign(&mut self, o: u8) {
        self.0 += i32::from(o);
    }
}
impl Neg for M {
    type Output = bool;
    fn neg(self) -> bool {
        self.0 < 0
    }
}
impl Not for M {
    type Output = M;
    fn not(self) -> M {
        M(!self.0)
    }
}
pub fn go(mut m: M) {
    let a = m + m;
//      ^ type: M
    let b = m + 1;
//      ^ type: i64
    m += 2;
    let c = -m;
//      ^ type: bool
    let d = !m;
//      ^ type: M
}
pub fn bad(m: M) {
    m + 1u8; // ERROR mismatched types
}
