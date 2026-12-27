// names: calling a method from another crate skips pub(crate) inherent methods and resolves to the trait (from regex).
use a::{Automaton, Dfa};
pub fn count(dfa: &Dfa) -> usize {
    dfa.pattern_len()
//      ^ def: a/src/lib.rs:2
}
