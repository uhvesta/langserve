//! What the variants of an enum hold that is written inside a macro's call.

macro_rules! ast_enum {
    ($(#[$m:meta])* $vis:vis enum $name:ident { $($var:ident($ty:ident),)* }) => {
        $(#[$m])* $vis enum $name { $($var($ty),)* }
        $(impl From<$ty> for $name { fn from(e: $ty) -> $name { $name::$var(e) } })*
    };
}

pub struct Path {
    pub leading: bool,
}
pub struct Group {
    pub len: usize,
}

ast_enum! {
    pub enum Type {
        Path(Path),
        Group(Group),
    }
}

pub fn look(t: &Type) -> usize {
    match t {
        Type::Path(p) => {
            let l = p.leading;
            //  ^ type: bool
            usize::from(l)
        }
        Type::Group(g) => {
            let n = g.len;
            //  ^ type: usize
            n
        }
    }
}

pub fn make() -> Type {
    let t = Type::Path(Path { leading: true });
    //  ^ type: Type
    t
}
