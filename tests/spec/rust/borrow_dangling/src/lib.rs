// lifetimes: a reference may not outlive the local it borrows.
pub fn a() -> &'static str {
    let s = String::new();
    &s // ERROR cannot return reference to local variable
}
pub fn b() {
    let r;
    {
        let x = 1u8;
        r = &x; // ERROR borrowed value does not live long enough
    }
    let y = *r;
}
pub fn c() -> &'static [u8] {
    &[1, 2, 3]
}
pub fn d() {
    let r = &String::from("kept");
    r.len();
}
