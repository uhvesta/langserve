// types: unique penv ADT bound with F_PAR | F_VAR unifies open type arg (`Helper<T, ?V>` -> `Helper<T, V>`).
use std::marker::PhantomData;
pub trait Insertable<Tab> {
    type Values;
    fn values(self) -> Self::Values;
}
pub struct ValuesClause<V, Tab>(PhantomData<(V, Tab)>);
pub struct ColVal<C, E>(PhantomData<(C, E)>);
pub struct Helper<T, V>(pub Option<T>, pub PhantomData<V>);

impl<T, Tab, V> Insertable<Tab> for Option<T>
where
    T: Insertable<Tab, Values = ValuesClause<V, Tab>>,
    Helper<T, V>: Insertable<Tab>,
{
    type Values = <Helper<T, V> as Insertable<Tab>>::Values;
    fn values(self) -> Self::Values {
        let p = PhantomData;
//          ^ type: PhantomData<V>
        let h = Helper(self, p);
//          ^ type: Helper<T, V>
        h.values()
    }
}

impl<T, Tab, C, E> Insertable<Tab> for Helper<T, ColVal<C, E>>
where
    T: Insertable<Tab, Values = ValuesClause<ColVal<C, E>, Tab>>,
{
    type Values = ValuesClause<ColVal<C, E>, Tab>;
    fn values(self) -> Self::Values {
        ValuesClause(PhantomData)
    }
}
