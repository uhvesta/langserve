// A file that no module names has a `Step` of its own; ranges go by the library's.
pub fn f(n: usize) -> u32 {
    let mut t = 0;
    for i in 0..n {
        let j = i;
        t += j as u32;
    }
    t
}
pub fn g(n: usize) {
    for _ in n {} // ERROR a number is no iterator
}
