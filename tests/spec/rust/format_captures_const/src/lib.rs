// A format string may name constants and statics.
pub mod output {
    pub(crate) const TAB: &str = "  ";
}
use output::TAB;
static COUNT: usize = 2;
pub fn go() -> String {
    println!("{TAB}x");
//             ^ def: 3
    let count = 1;
    format!("{COUNT:>3} {count}")
//            ^ def: 6
}
