// special-types-and-traits: Copy requires Clone.
#[derive(Copy)]
pub struct C; // ERROR Clone is not satisfied
