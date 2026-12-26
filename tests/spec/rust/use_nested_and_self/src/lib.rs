// items/use-declarations: nested groups, self in braces, renames and underscore imports.
pub mod lib {
    pub mod shapes {
        pub struct Circle(pub f64);
        pub fn unit() -> Circle {
            Circle(1.0)
        }
        pub trait Area {
            fn area(&self) -> f64;
        }
        impl Area for Circle {
            fn area(&self) -> f64 {
                3.0 * self.0 * self.0
            }
        }
    }
    pub const N: u8 = 1;
}
use lib::{
    shapes::{self, Area as _, Circle as Round},
    N as COUNT,
};
pub fn go() -> f64 {
    let c: Round = shapes::unit();
//      ^ type: Circle
    c.area() + f64::from(COUNT)
}
pub fn bad() -> Circle { // ERROR cannot find type
    loop {}
}
