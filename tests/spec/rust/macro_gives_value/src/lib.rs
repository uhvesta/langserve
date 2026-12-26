//! What a macro gives where a value is expected, and bounds that settle a parameter behind a reference.
use std::collections::BTreeMap;

macro_rules! id { ($($t:tt)*) => { $($t)* }; }
// `cfg_if!` ends with a call that makes nothing.
macro_rules! last { ($($t:tt)*) => { id! { $($t)* } id! {} }; }

pub fn tail() -> &'static str { last! { "a" } }

lazy_static::lazy_static! { static ref LIMIT: u32 = 3; }
pub fn limit() -> u32 { *LIMIT }

#[derive(PartialEq, Eq, PartialOrd, Ord)]
pub struct Id(u32);
pub fn missing(m: &BTreeMap<Id, u32>, w: &BTreeMap<Id, String>) -> usize { m.keys().filter(|id| !w.contains_key(id)).count() }

// Safe before the edition of 2024.
pub fn put() { std::env::set_var("A", "b"); }

pub fn wrong() -> u32 { *Id(1) } // ERROR a number cannot be dereferenced
