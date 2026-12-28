// types: a bound of the function gives the parameters of the impl that asks for it.
use std::marker::PhantomData;

pub trait ToSql<St> {}
pub trait Fragment {}
pub struct Raw<St, V> {
    pub value: V,
    pub p: PhantomData<St>,
}
impl<St, V: ToSql<St>> Fragment for Raw<St, V> {}

pub fn bind<'f, St: 'f, V: ToSql<St> + 'f>(all: &mut Vec<Box<dyn Fragment + 'f>>, value: V) {
    let p = PhantomData;
//      ^ type: PhantomData<St>
    all.push(Box::new(Raw { value, p }) as Box<_>);
}

pub fn wants<F: Fragment>(f: F) {
    let _ = f;
}
pub fn passed<St, V: ToSql<St>>(value: V) {
    let p = PhantomData;
//      ^ type: PhantomData<St>
    wants(Raw { value, p });
}
