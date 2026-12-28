// items: a type that holds itself has no size, a trait cannot be above itself, an alias not its own name.
use std::mem::ManuallyDrop;
use std::rc::Rc;
pub struct Tree {
    pub left: Option<Box<Tree>>,
    pub all: Vec<Tree>,
    pub up: Option<Rc<Tree>>,
    pub f: fn(Tree) -> Tree,
    pub r: Option<&'static Tree>,
}
pub struct One { // ERROR recursive type
    pub two: (u8, Two),
}
pub struct Two { // ERROR recursive type
    pub ones: [One; 2],
}
pub enum List { // ERROR recursive type
    End,
    Next(u8, Option<List>),
}
pub enum Fine {
    End,
    Next(Box<Fine>),
}
pub struct Holder {
    pub tree: Tree,
    pub fine: Fine,
}
pub union Raw {
    pub a: ManuallyDrop<Vec<u8>>,
    pub b: &'static String,
    pub c: [u8; 2],
}
pub union Drops {
    pub a: u8,
    pub b: Vec<u8>, // ERROR may need dropping
}
pub trait Low: Middle {} // ERROR cycle detected
pub trait Middle: Clone + High {}
pub trait High: Low {}
pub trait Plain: AsRef<dyn Other> {}
pub trait Other {
    fn f(&self, p: &dyn Plain);
}
pub type Result<T> = std::result::Result<T, u8>;
pub type Pair<T> = (T, Result<T>);
pub type Again = Vec<Again>; // ERROR cycle detected
pub mod inner {
    pub type Pair = super::Pair<u8>;
    pub fn up() -> super::Again2 {
        super::super::Again2 // ERROR too many leading `super`
    }
    pub mod deeper {
        pub(super) fn g() -> crate::Again2 {
            super::super::Again2
        }
    }
}
pub struct Again2;
