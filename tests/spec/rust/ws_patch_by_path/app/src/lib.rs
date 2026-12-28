// `[patch]` says which `zzglean` it is, though another here has that name, and `zztools` 0.14 is a
// shim over the vendored 0.15.
use zzglean::metrics;
use zzglean::Stub; // ERROR only the other one has it
use zztools::Tools;
use zztools::Nothing; // ERROR neither has it
pub fn old() -> u8 {
    old::before()
}
pub fn f() -> (u8, Tools) {
    (metrics(), Tools)
}
