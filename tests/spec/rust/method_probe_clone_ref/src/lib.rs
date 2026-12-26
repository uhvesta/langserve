// expressions/method-call: clone of a reference to a non-Clone type clones the reference.
pub struct NoClone;
#[derive(Clone)]
pub struct Yes;
pub fn go(a: &NoClone, b: &Yes) {
    let x = a.clone();
//      ^ type: &NoClone
    let y = b.clone();
//      ^ type: Yes
}
pub fn bad(a: &NoClone) -> NoClone {
    a.clone() // ERROR mismatched types
}
