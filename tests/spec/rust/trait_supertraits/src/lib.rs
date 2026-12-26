// items/traits: a bound on a subtrait gives the supertrait's items; an impl needs the supertrait.
pub trait Named {
    fn name(&self) -> String;
}
pub trait Greets: Named {
    fn greet(&self) -> String {
        "hi ".to_owned() + &self.name()
    }
}
pub struct P;
impl Named for P {
    fn name(&self) -> String {
        "p".into()
    }
}
impl Greets for P {}
pub fn go<T: Greets>(t: &T) -> String {
    t.name() + &t.greet()
}
pub struct Q;
impl Greets for Q {} // ERROR Q does not implement the supertrait
