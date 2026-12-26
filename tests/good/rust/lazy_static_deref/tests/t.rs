#[macro_use]
extern crate lazy_static;
lazy_static! {
    /// Documentation!
    pub static ref NUMBER: u32 = 3;
    static ref BOXES: [Box<u32>; 2] = [Box::new(1), Box::new(2)];
}
#[test]
fn t() { assert_eq!(*NUMBER, 3); assert_eq!(*BOXES[0], 1); assert_eq!(&*BOXES, &[Box::new(1), Box::new(2)]); }
