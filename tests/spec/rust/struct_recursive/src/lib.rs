// items/structs, types: a type cannot contain itself without indirection.
pub struct Ok1 {
    pub next: Option<Box<Ok1>>,
    pub all: Vec<Ok1>,
}
pub struct Bad { // ERROR recursive type has infinite size
    pub next: Option<Bad>,
}
