// names: calling a constructor through a type alias points to the alias (as rustc does) (from axum).
pub struct Inner<T>(pub T);
impl<T> Inner<T> {
    pub fn new(t: T) -> Self { Self(t) }
}
pub type Req<T = ()> = Inner<T>;
pub fn make() -> Req<()> {
    Req::new(())
//  ^ def: 6
}
