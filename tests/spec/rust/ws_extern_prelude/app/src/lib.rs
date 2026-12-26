// preludes, names: a renamed dependency is in scope by its new name only.
use shapes_lib::{square, Square};

pub mod m {
    pub fn go() -> u32 {
        let s = ::shapes_lib::square!(2);
        s.area() + shapes_lib::shapes::Sq(1).area()
    }
}
pub fn go() -> u32 {
    let s: Square = square!(3);
    s.area()
}
pub fn bad_method(s: Square) -> u32 {
    s.secret() // ERROR private method
}
pub fn bad_item() {
    shapes_lib::internal(); // ERROR private function
}
