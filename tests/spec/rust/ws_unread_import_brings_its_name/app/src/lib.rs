// An import that cannot be followed brings its own name and no other: the traits of other crates stay out of it.
mod globbed;
mod made;
use made::Made;
pub enum Kind {
    None,
}
pub struct Text<'a> {
    pub source: &'a str,
    pub kind: Kind,
}
impl Text<'_> {
    pub fn set(&mut self) -> Made {
        let first = self.source.chars().next();
//          ^ type: Option<char>
        let _ = first;
        self.kind = "x"; // ERROR mismatched types
        Made
    }
    pub fn right(&mut self) {
        let _ = self.source.chars().next();
        self.kind = Kind::None;
    }
}
