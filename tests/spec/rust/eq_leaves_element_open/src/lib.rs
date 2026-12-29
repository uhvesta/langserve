// operators: `a == b` does not say that both are of one type: what a vector holds may be settled only later.
pub fn modes(all: &[&'static str]) -> Vec<String> {
    let mut modes = Vec::new();
    for mode in all.iter().copied() {
        if !modes.iter().any(|held| held == mode) {
            modes.push(mode.to_string());
        }
    }
    modes
}
pub fn direct(names: &[&str]) -> Vec<String> {
    let mut out = Vec::new();
    for n in names {
        if out.iter().any(|h| h == n) {
            continue;
        }
        out.push(n.to_string());
    }
    out
}
pub fn wrong(all: &[&'static str]) -> Vec<u8> {
    let mut modes = Vec::new();
    for mode in all.iter().copied() {
        if !modes.iter().any(|held| held == mode) {
            modes.push(mode.to_string());
        }
    }
    modes // ERROR mismatched types
}
#[derive(PartialEq, Default)]
pub struct Own(u8);
pub fn learnt(o: Own, n: u16) -> bool {
    let a = Default::default();
    let b = Default::default();
    let same = o == a && n == b;
    let c = a;
//      ^ type: Own
    let d = b;
//      ^ type: u16
    let _ = (c, d);
    same
}
