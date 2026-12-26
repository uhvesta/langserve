// dynamically-sized-types: parameters are Sized unless ?Sized says otherwise.
pub fn sized<T>(_: &T) {}
pub fn unsized_ok<T: ?Sized + AsRef<str>>(t: &T) -> usize {
    t.as_ref().len()
}
pub fn go(s: &str) -> usize {
    unsized_ok(s)
}
pub fn bad(s: &str) {
    sized(s); // ERROR str is not Sized
}
pub fn by_value(x: [u8]) {} // ERROR size not known at compile time
