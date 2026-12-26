// subtyping, lifetimes: a longer lifetime stands for a shorter one only as the bounds allow.
pub fn ok<'a, 'b: 'a>(a: &'a u8, b: &'b u8, c: bool) -> &'a u8 {
    if c {
        a
    } else {
        b
    }
}
pub fn bad<'a, 'b>(a: &'a u8, b: &'b u8) -> &'a u8 {
    b // ERROR lifetime may not live long enough
}
pub fn invariant<'a>(v: &mut Vec<&'a u8>, x: &u8) {
    v.push(x); // ERROR borrowed data escapes
}
pub fn stat(x: &u8) -> &'static u8 {
    x // ERROR lifetime may not live long enough
}
