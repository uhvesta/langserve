// accepted: a file that is only text to the crate, as a small library kept for tests is, declares
// nothing, nor do the macros it calls.
pub const MODEL: &str = include_str!("model.rs");

pub fn sum(n: usize) -> usize {
    let mut t = 0;
    for i in 0..n {
        t += i;
    }
    for i in 0..=n {
        t += i;
    }
    t
}
