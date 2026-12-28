// types: of two impls that macros keep for one system each, the one an ordinary build has (from tokio's fs::OpenOptions).
macro_rules! cfg_windows {
    ($($item:item)*) => { $( #[cfg(any(all(doc, docsrs), windows))] $item )* }
}
macro_rules! feature {
    (#![$meta:meta] $($item:item)*) => { $( #[cfg(any(all(doc, docsrs), $meta))] $item )* }
}

#[derive(Default)]
pub struct Options(i64);

feature! {
    #![unix]

    impl Options {
        pub fn mode(&mut self, m: u32) -> &mut Options {
            self.0 = i64::from(m);
            self
        }

        pub fn custom_flags(&mut self, flags: i32) -> &mut Options {
            self.0 = i64::from(flags);
            self
        }
    }
}

cfg_windows! {
    impl Options {
        pub fn custom_flags(&mut self, flags: u32) -> &mut Options {
            self.0 = i64::from(flags);
            self
        }
    }
}

pub fn f(o: &mut Options, n: i32) {
    o.mode(3).custom_flags(n);
    o.custom_flags(""); // ERROR mismatched types
}
