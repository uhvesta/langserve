// types: indexing a Vec with a custom Index<Id> impl infers the element type (from regex).
use core::ops::Index;
#[derive(Copy, Clone)]
pub struct Id(pub usize);
impl<T> Index<Id> for Vec<T> {
    type Output = T;
    fn index(&self, id: Id) -> &T { &self[id.0] }
}
pub fn get(table: &Vec<Id>, i: Id) -> Id {
    let x = table[i];
//      ^ type: Id
    x
}
