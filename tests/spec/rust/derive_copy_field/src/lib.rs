// attributes/derive, special traits: Copy needs every field to be Copy.
#[derive(Clone, Copy)]
pub struct B { // ERROR Copy cannot be implemented
    pub s: String,
}
