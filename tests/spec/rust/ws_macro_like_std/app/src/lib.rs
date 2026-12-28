// `format!` is what the `use` brings, and what looks like an array in it is none.
use fmtr::{format, Line, Text};
pub fn go() -> fmtr::Out {
    format!(1, [Text("a"), Line, Text("b")]).unwrap()
}
#[cfg(test)]
mod tests {
    use super::*;
    pub fn go() -> fmtr::Out {
        let out = format!(1, [Text("a"), Line, Text("b")]).expect("fits");
        out
    }
}
pub mod within {
    pub fn go() -> fmtr::Out {
        use fmtr::{format, Line, Text};
        struct Own;
        impl fmtr::Format for Own {}
        let out = format!(1, [Text("a"), Line, Own]).expect("fits");
        out
    }
}
pub fn bad() -> u8 {
    Line // ERROR a line is no number
}
