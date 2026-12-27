// gap: tuple-struct field access through `Arc<Inner>` (`self.0.utf8`, as in `regex-automata/src/nfa/thompson/nfa.rs:883`).
use std::sync::Arc;

pub(crate) struct Inner {
    pub(crate) utf8: bool,
    pub(crate) start_pattern: Vec<usize>,
}

pub struct NFA(
    // Multi-line comment between open paren and field type (matches regex-automata nfa.rs:190-202).
    Arc<Inner>,
);

impl NFA {
    pub fn is_utf8(&self) -> bool {
        let f = self.0.utf8;
//          ^ type: bool
        let _ = &self.0;
//                    ^ type: Arc<Inner>
        let _ = self.0.start_pattern.len();
//                     ^ type: Vec<usize>
        f
    }
}
