// borrowing: a shared or mutable borrow still in use forbids a conflicting one.
pub fn ok() {
    let mut v = vec![1u8];
    let a = &mut v;
    a.push(2);
    let b = &v;
    let n = b.len();
}
pub fn two_mut() {
    let mut v = vec![1u8];
    let a = &mut v;
    let b = &mut v; // ERROR cannot borrow as mutable more than once
    a.push(1);
    b.push(1);
}
pub fn mut_while_shared() {
    let mut v = vec![1u8];
    let first = &v[0];
    v.push(2); // ERROR cannot borrow as mutable while borrowed
    let x = *first;
}
pub fn assign_while_borrowed() {
    let mut n = 0u8;
    let r = &n;
    n = 1; // ERROR cannot assign while borrowed
    let x = *r;
}
pub fn move_while_borrowed() {
    let s = String::new();
    let r = &s;
    let t = s; // ERROR cannot move out while borrowed
    r.len();
}
