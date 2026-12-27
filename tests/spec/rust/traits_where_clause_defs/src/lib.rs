// defs: second and later where-clause predicate subjects resolve to their declarations, not Hit.none().
pub struct A;
pub struct B;
pub trait Ext {
    fn go(self)
    where
        Self: Sized,
        A: Sized,
//      ^ def: 2
        B: Sized;
//      ^ def: 3
}
