// A vendored crate is read like one from the registry: its macros are exported from any of its files.
use zzquote::format_ident;
use zzquote::Gone; // ERROR it has none
pub fn f() -> u8 {
    format_ident!()
}
