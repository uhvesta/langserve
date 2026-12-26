// orphan rules: an uncovered type parameter may not come before the first local type.
pub struct L;
impl<T> PartialEq<L> for T { // ERROR type parameter must be used as the argument of a local type
    fn eq(&self, _: &L) -> bool {
        true
    }
}
