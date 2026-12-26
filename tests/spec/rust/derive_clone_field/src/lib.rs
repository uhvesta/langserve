// attributes/derive: a derived Clone needs every field to be Clone.
pub struct Plain;
#[derive(Clone)]
pub struct A {
    pub p: Plain, // ERROR Clone is not satisfied
}
