// types/closure: a closure holds its borrow as long as it lives.
pub fn go() {
    let mut n = 0u8;
    let mut inc = || n += 1;
    inc();
    let seen = n;
}
pub fn bad() {
    let mut n = 0u8;
    let mut inc = || n += 1;
    let seen = n; // ERROR cannot use n while mutably borrowed
    inc();
}
pub fn bad_mut() {
    let n = 0u8;
    let mut inc = || n += 1; // ERROR cannot borrow as mutable
    inc();
}
