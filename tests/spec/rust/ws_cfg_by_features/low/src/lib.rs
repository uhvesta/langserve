// Each name twice, the one that is not built first; which features are on is said by who asks for the crate.
#[cfg(not(feature = "more"))]
pub fn more() -> u8 { 0 }
#[cfg(feature = "more")]
pub fn more() -> u16 { 0 }

#[cfg(not(feature = "deep"))]
pub fn deep() -> u8 { 0 }
#[cfg(feature = "deep")]
pub fn deep() -> u16 { 0 }

#[cfg(feature = "never")]
pub fn never() -> u8 { 0 }
#[cfg(not(feature = "never"))]
pub fn never() -> u16 { 0 }
