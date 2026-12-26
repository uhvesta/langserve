// borrowing: a &mut borrow needs a mutable place, including autoref for &mut self methods.
pub fn a() {
    let v: Vec<u8> = Vec::new();
    v.push(1); // ERROR cannot borrow as mutable
}
pub fn b(x: u8) {
    let r = &mut x; // ERROR cannot borrow as mutable
}
pub fn c(v: &Vec<u8>) {
    v.push(1); // ERROR cannot borrow as mutable
}
pub fn d(v: &mut Vec<u8>, mut w: Vec<u8>) {
    v.push(1);
    w.push(2);
}
