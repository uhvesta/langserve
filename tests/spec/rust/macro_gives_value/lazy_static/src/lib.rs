#[macro_export]
macro_rules! lazy_static {
    (static ref $n:ident : $t:ty = $e:expr;) => {
        #[allow(non_camel_case_types)]
        struct $n { __private: () }
        static $n: $n = $n { __private: () };
        impl std::ops::Deref for $n {
            type Target = $t;
            fn deref(&self) -> &$t { static V: std::sync::OnceLock<$t> = std::sync::OnceLock::new(); V.get_or_init(|| $e) }
        }
    };
}
