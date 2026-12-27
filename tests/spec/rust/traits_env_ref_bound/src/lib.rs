// types: unique penv bound on reference with type param (`&'a T: Insertable<Tab>`) resolves projection.
pub trait Insertable<Tab> {
    type Values;
    fn values(self) -> Self::Values;
}
pub fn go<'a, T, Tab>(xs: &'a [T; 2])
where
    &'a T: Insertable<Tab>,
{
    let f = xs.iter().map(Insertable::values);
//      ^ type: std::iter::Map<std::slice::Iter<'_, T>, fn(&T) -> <&T as Insertable<Tab>>::Values {<&T as Insertable<Tab>>::values}>
    let _ = f;
}
