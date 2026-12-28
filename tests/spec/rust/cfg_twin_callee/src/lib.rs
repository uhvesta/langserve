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
pub fn own(_: u8) {}
pub fn bad() {
    own("one"); // ERROR a string is no number
}
