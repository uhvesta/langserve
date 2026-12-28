// A numbered field is where its type is written, a derive macro the function that is it.
use make::Shape;
#[derive(Shape)]
//       ^ def: ../../make/src/lib.rs:4
pub struct Two<T>(
    pub T,
    // The second.
    #[allow(dead_code)]
    (u8, T),
);
pub fn go(t: &Two<char>) -> char {
    let a = t.0;
//            ^ def: 6
    let b = &t.1;
//             ^ def: 9
    let _ = b;
    a
}
