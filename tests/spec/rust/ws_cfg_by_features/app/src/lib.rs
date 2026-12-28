// Of two declarations under `cfg` the one is meant that is built with the default features.
#[cfg(not(feature = "wide"))]
pub struct Wrap(pub u8);
#[cfg(feature = "wide")]
pub struct Wrap(pub u16);

#[cfg(feature = "loud")]
fn say() -> u8 { 1 }
#[cfg(not(feature = "loud"))]
fn say() -> u16 { 1 }

pub struct Text;
impl Text {
    #[cfg(not(feature = "wide"))]
    pub fn wrap(&self) -> u8 { 0 }
    #[cfg(feature = "wide")]
    pub fn wrap(&self) -> u16 { 0 }
}

macro_rules! cfg_loud { ($($i:item)*) => { $(#[cfg(feature = "loud")] $i)* } }
macro_rules! cfg_not_loud { ($($i:item)*) => { $(#[cfg(not(feature = "loud"))] $i)* } }
cfg_loud! { pub struct Clock(pub u8); }
cfg_not_loud! { pub struct Clock(pub u16); }

pub fn items(w: Wrap, t: Text, c: Clock) -> u16 {
//              ^ def: 5
//                                ^ def: 23
    let a = say();
//      ^ type: u16
    let b = t.wrap();
//      ^ type: u16
//            ^ def: 17
    let k = low::more();
//      ^ type: u16
    let d = low::deep();
//      ^ type: u16
    let n = low::never();
//      ^ type: u16
    a + b + w.0 + c.0 + k + d + n
}

pub fn locals(x: u32) -> u32 {
    #[cfg(feature = "wide")]
    let y = 1u32;
    #[cfg(not(feature = "wide"))]
    let y = "";
    #[cfg(feature = "loud")]
    let x = "";
    let z = y;
//      ^ type: u32
//          ^ def: 44
    x + z
//  ^ def: 42
}

pub fn wrong(t: Text) {
    let _: u16 = t.wrap();
    #[cfg(feature = "wide")]
    let y = 1u32;
    #[cfg(not(feature = "wide"))]
    let y = 2u64;
    let _: &str = t; // ERROR
    let _ = y;
}
