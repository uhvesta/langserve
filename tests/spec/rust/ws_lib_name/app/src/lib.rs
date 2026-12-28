// `[lib] name = ".."` says what a package's library is called.
use gadget::Wheel;
use my_gadget::wheel as gone; // ERROR that is the package's name, not the library's

pub fn go() -> u8 {
    let w: Wheel = gadget::wheel();
    let y: char = gadget::wheel().size; // ERROR a u8
    let _ = y;
    w.size
}
