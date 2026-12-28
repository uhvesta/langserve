// Which platform's `Device::new` it is, and so what that takes, is for the build to say.
#[cfg(feature = "linux")]
#[path = "linux.rs"]
pub mod platform;
#[cfg(not(feature = "linux"))]
#[path = "mock.rs"]
pub mod platform;
pub use platform::Device;

pub fn go() -> bool {
    Device::new("one").is_ok()
}
/// What each platform's device is made from is its own.
pub trait Hid: Sized {
    type From;
    fn open(from: Self::From) -> Option<Self>;
}
pub fn hid() -> bool {
    Device::open("one").is_some()
}
pub struct Same;
impl Hid for Same {
    type From = u8;
    fn open(_: u8) -> Option<Same> {
        Some(Same)
    }
}
pub fn same() -> bool {
    Same::open("one").is_some() // ERROR this one is the same everywhere
}
pub fn own(_: u8) {}
pub fn bad() {
    own("one"); // ERROR a string is no number
}
