// `use tool::tool` brings in the macro alone, not the private module: `tool` is still the crate.
use tool::{tool, Tool};

pub fn go() -> Tool {
    let t = tool!(1);
    let n: u8 = t.0;
    let s: tool::Tool = tool::Tool(n);
    s
}
pub fn bad() -> tool::Gone { // ERROR the crate has no such type
    loop {}
}
