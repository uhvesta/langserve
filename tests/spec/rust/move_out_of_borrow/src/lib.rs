// ownership: a value behind a reference, index or Drop type cannot be moved out.
pub struct D {
    pub s: String,
}
impl Drop for D {
    fn drop(&mut self) {}
}
pub fn a(r: &String) -> String {
    *r // ERROR cannot move out of a shared reference
}
pub fn b(v: Vec<String>) -> String {
    v[0] // ERROR cannot move out of index
}
pub fn c(d: D) -> String {
    d.s // ERROR cannot move out of a type which implements Drop
}
pub fn d(r: &Option<String>) -> usize {
    match r {
        Some(s) => s.len(),
        None => 0,
    }
}
