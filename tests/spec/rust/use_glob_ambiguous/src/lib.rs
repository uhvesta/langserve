// items/use-declarations: two globs bringing one name are an error only where the name is used.
pub mod a {
    pub struct T;
    pub struct Only;
}
pub mod b {
    pub struct T;
}
pub mod unused {
    use crate::a::*;
    use crate::b::*;
    pub fn go() -> Only {
        Only
    }
}
pub mod used {
    use crate::a::*;
    use crate::b::*;
    pub fn go() {
        let _ = T; // ERROR ambiguous name
    }
}
