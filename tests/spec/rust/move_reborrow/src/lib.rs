// type-coercions, reborrow: a &mut passed to a &mut parameter is reborrowed, to a generic it moves.
pub fn take(_: &mut u8) {}
pub fn generic<T>(_: T) {}
pub fn ok(r: &mut u8) {
    take(r);
    take(r);
    let again: &mut u8 = r;
    *again += 1;
    *r += 1;
}
pub fn bad(r: &mut u8) {
    generic(r);
    *r = 1; // ERROR use of moved value
}
