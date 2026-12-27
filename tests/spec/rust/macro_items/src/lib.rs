//! Items that macros write: in modules, in impls, by other macros, and with names of their caller.

macro_rules! wrap {
    ($name:ident, $inner:ty) => {
        pub struct $name(pub $inner);

        impl $name {
            pub fn get(&self) -> &$inner {
                &self.0
            }
        }
    };
}

macro_rules! getters {
    ($($field:ident: $ty:ty),* $(,)?) => {
        $(pub fn $field(&self) -> $ty { self.$field.clone() })*
    };
}

macro_rules! make_maker {
    ($maker:ident, $ty:ty) => {
        macro_rules! $maker {
            ($f:ident) => {
                pub fn $f(x: $ty) -> $ty { x }
            };
        }
    };
}

macro_rules! tuples {
    ($(($($t:ident)+))+) => {
        $(impl<$($t: Size),+> Size for ($($t,)+) {
            fn size(&self) -> usize {
                #[allow(non_snake_case)]
                let ($($t,)+) = self;
                0 $(+ $t.size())+
            }
        })+
    };
}

wrap!(Meters, f64);

pub struct Point {
    x: i32,
    label: String,
}

impl Point {
    getters!(x: i32, label: String);
}

make_maker!(keep_u8, u8);
keep_u8!(same);

pub trait Size {
    fn size(&self) -> usize;
}

impl Size for u8 {
    fn size(&self) -> usize {
        1
    }
}

tuples! { (A) (A B) (A B C) }

macro_rules! swap_free {
    ($a:expr) => {{
        let t = 1u8;
        let _ = t;
        $a
    }};
}

pub fn uses(m: &Meters, p: &Point) {
    let a = m.get();
    //  ^ type: &f64
    let b = p.x();
    //  ^ type: i32
    let c = p.label();
    //  ^ type: std::string::String
    let d = same(3);
    //  ^ type: u8
    let e = (1u8, 2u8, 3u8).size();
    //  ^ type: usize
    // `t` in the macro is another than this one.
    let t = "text";
    let f = swap_free!(t);
    //  ^ type: &str
    let _ = (a, b, c, d, e, f);
}
