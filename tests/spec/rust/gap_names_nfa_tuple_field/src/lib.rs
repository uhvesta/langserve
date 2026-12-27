// gap: tuple-struct field access through `Arc<Inner>` (`self.0.utf8`, as in `regex-automata/src/nfa/thompson/nfa.rs:883`).
use std::sync::Arc;

pub(crate) struct Inner {
    pub(crate) utf8: bool,
    pub(crate) start_pattern: Vec<usize>,
}

pub struct NFA(
    // Multi-line comment exceeding 400 bytes between open paren and field type (matches regex-automata nfa.rs:190-202).
    // We make NFAs reference counted primarily for two reasons. First is that the NFA type itself is quite large
    // (at least 0.5KB), and so it makes sense to put it on the heap by default anyway. Second is that, for Arc
    // specifically, this enables cheap clones. This tends to be useful because several structures all want to
    // hang on to an NFA for use during search time without deep cloning.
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
