// The name of a generic associated type in a bound is the trait's.
pub trait Backend {
    type Collector<'a>;
}
pub struct Raw<T>(pub T);
pub fn f<DB>(_: DB)
where
    for<'a> DB: Backend<Collector<'a> = Raw<DB>>,
{
}
