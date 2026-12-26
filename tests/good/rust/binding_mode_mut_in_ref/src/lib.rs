use std::error::Error;
pub enum State<'a> { Linked { next: Option<&'a (dyn Error + 'static)> }, Buffered { rest: std::vec::IntoIter<&'a (dyn Error + 'static)> } }
use State::*;
pub struct Chain<'a> { state: State<'a> }
impl<'a> Chain<'a> {
    pub fn next_back(&mut self) -> Option<&'a (dyn Error + 'static)> {
        match &mut self.state {
            Linked { mut next } => {
                let mut rest = Vec::new();
                while let Some(cause) = next {
                    next = cause.source();
                    rest.push(cause);
                }
                let mut rest = rest.into_iter();
                let last = rest.next_back();
                self.state = Buffered { rest };
                last
            }
            Buffered { rest } => rest.next_back(),
        }
    }
    pub fn len(&self) -> usize {
        match &self.state {
            Linked { mut next } => {
                let mut len = 0;
                while let Some(cause) = next {
                    next = cause.source();
                    len += 1;
                }
                len
            }
            Buffered { rest } => rest.len(),
        }
    }
}
