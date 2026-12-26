//! What macros write is known well enough to say where it is used wrongly.

macro_rules! wrap {
    ($name:ident, $inner:ty) => {
        pub struct $name(pub $inner);

        impl $name {
            pub fn get(&self) -> $inner {
                self.0
            }
        }
    };
}

wrap!(Meters, f64);

pub fn right(m: &Meters) -> f64 {
    m.get()
}

pub fn wrong(m: &Meters) -> String {
    m.get() // ERROR
}
