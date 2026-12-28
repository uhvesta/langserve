//! A trait of one's own named as one of the library's that ranges rest on: `core::iter::Step`.

pub trait Step {
    fn go(&self) -> u32;
}

pub struct Walk;

impl Step for Walk {
    fn go(&self) -> u32 {
        1
    }
}

impl Step for u8 {
    fn go(&self) -> u32 {
        2
    }
}

pub fn sum(v: &[u32], w: &Walk) -> u32 {
    let mut n = w.go() + 3u8.go();
    for i in 0..v.len() {
        n += v[i];
    }
    for i in 0u8..=9 {
        n += u32::from(i);
    }
    let s: u32 = (1..4u32).map(|x| x * 2).sum();
    n + s
}

pub fn wrong(w: Walk) {
    for _ in w {} // ERROR is not an iterator
}
