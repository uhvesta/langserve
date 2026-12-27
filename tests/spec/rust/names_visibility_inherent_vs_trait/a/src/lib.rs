pub trait Automaton {
    fn pattern_len(&self) -> usize;
}
pub struct Dfa(pub usize);
impl Dfa {
    pub(crate) fn pattern_len(&self) -> usize { self.0 }
}
impl Automaton for Dfa {
    fn pattern_len(&self) -> usize { self.0 }
}
