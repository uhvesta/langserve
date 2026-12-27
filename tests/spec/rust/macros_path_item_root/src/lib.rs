// names: $i:item matching a path-qualified macro invocation and leading `::` macro call.
extern crate self as self_alias;

pub mod m {
    #[macro_export]
    macro_rules! make_val {
        ($name:ident, $v:expr) => {
            pub fn $name() -> i32 { $v }
        };
    }
    pub use crate::make_val;
}

macro_rules! wrap_item {
    ($i:item) => { $i };
}

wrap_item!(m::make_val!(forty_two, 42););
wrap_item!(::self_alias::make_val!(seven, 7););
::self_alias::make_val!(nine, 9);

macro_rules! add_one {
    ($e:expr) => { $e + 1 };
}
pub(crate) use add_one;

pub fn get() -> i32 {
    let a = forty_two();
    //  ^ type: i32
    let b = crate::add_one!(a);
    //  ^ type: i32
    let c = ::self_alias::add_one!(seven());
    //  ^ type: i32
    let d = nine();
    //  ^ type: i32
    b + c + d
}
