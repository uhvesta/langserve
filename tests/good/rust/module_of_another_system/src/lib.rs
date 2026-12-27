#[cfg(windows)]
mod win;
#[cfg(unix)]
mod nix;
#[cfg(windows)]
pub use win::place;
#[cfg(unix)]
pub use nix::place;
