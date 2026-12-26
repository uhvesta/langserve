// borrowing: a method's &mut receiver may read the same value in its arguments.
pub fn ok() {
    let mut v = vec![1usize];
    v.push(v.len());
    v[0] += v.len();
    let mut n = 1u8;
    n += n;
    let mut p = (0u8, 1u8);
    let a = &mut p.0;
    let b = &mut p.1;
    *a += *b;
}
pub fn bad() {
    let mut v = vec![String::new()];
    v.insert(0, v.remove(0)); // ERROR cannot borrow as mutable more than once
}
