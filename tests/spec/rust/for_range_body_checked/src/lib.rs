// What a range counts through is known, so a body that has one is checked like any other.
use std::net::Ipv4Addr;
pub fn a(n: usize) -> usize {
    let mut s = 0;
    for i in 0..n {
        s += i;
    }
    let _x: String = s; // ERROR a number is no string
    s
}
pub fn b(p: Ipv4Addr, q: Ipv4Addr, c: char, n: i128) -> u32 {
    let mut k = 0;
    for _ in p..q {
        k += 1;
    }
    for d in 'a'..=c {
        k += d as u32;
    }
    for _ in 0..=n {
        k += 1;
    }
    for x in (0u8..3).rev() {
        k += u32::from(x);
    }
    k
}
pub fn c(p: Ipv4Addr, c: char) -> u8 {
    for _ in p.. {}
    for _ in 'a'..c {}
    "x" // ERROR text is no number
}
#[derive(Clone, PartialEq, PartialOrd)]
pub struct Own(u8);
pub fn d(a: Own, b: Own) {
    for _ in a..b {} // ERROR nothing counts through this
}
pub fn e() {
    for _ in 0.0..1.0 {} // ERROR nor through these
}
