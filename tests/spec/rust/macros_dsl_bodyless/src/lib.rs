// names: macro DSL with bodyless enum/impl/fn/trait declarations (from buck2 arena_kinds!).
pub trait Tag {
    const ID: u8;
}

pub trait Base {
    fn base(&self) -> u8;
}

macro_rules! arena_kinds {
    (
        enum $tag:ident;
        impl $kind_tag:ident;
        fn $dispatch:ident;
        trait $visitor:ident: $base:ident;
        unit { $($u:ident = $utag:literal,)* }
    ) => {
        #[derive(Copy, Clone)]
        pub enum $tag {
            $($u = $utag,)*
        }
        $(pub struct $u;)*
        $(impl $kind_tag for $u { const ID: u8 = $utag; })*
        pub trait $visitor {
            fn visit(&self) -> u8;
        }
        pub fn $dispatch<V: $visitor>(kind: $tag, v: &V) -> u8 {
            match kind {
                $($tag::$u => v.visit(),)*
            }
        }
    };
}

arena_kinds! {
    enum Kind;
    impl Tag;
    fn dispatch;
    trait Visitor: Base;
    unit {
        None = 0,
        One = 1,
    }
}

struct V;
impl Visitor for V {
    fn visit(&self) -> u8 {
        7
    }
}

pub fn run() -> u8 {
    let x = dispatch(Kind::One, &V);
    //  ^ type: u8
    x
}
