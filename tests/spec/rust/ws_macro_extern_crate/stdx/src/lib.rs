#[macro_export]
macro_rules! tree_crates {
    ($(extern crate $from:ident or $also:ident;)*) => {
        $(
            #[cfg(feature = "in-tree")]
            extern crate $from;
            #[cfg(not(feature = "in-tree"))]
            extern crate $also as $from;
        )*
    };
}
// The same by the library's `cfg_select!`.
#[macro_export]
macro_rules! select_crates {
    ($(extern crate $from:ident or $also:ident;)*) => {
        ::std::cfg_select! {
            feature = "in-tree" => {
                $( extern crate $from; )*
            }
            _ => {
                $( extern crate $also as $from; )*
            }
        }
    };
}
