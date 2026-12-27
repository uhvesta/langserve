// gap: `#[macro_use] mod crate_root; crate_root!();` in a dependency crate (as in `serde_core-1.0.228/src/lib.rs:106-111`, blocking `axum` `DeserializeOwned` and `ripgrep` `SerializeStruct`).
use core_mod::de::DeserializeOwned;

pub fn accept<T: DeserializeOwned>(_v: T) {}
