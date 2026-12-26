// items/modules: out-of-line modules as name.rs and name/mod.rs, with a nested inline module.
pub mod shapes;
pub mod util;
use shapes::Rect;
pub fn go() -> u32 {
    let r = Rect::new(2, 3);
//      ^ type: Rect
//                ^ def: shapes.rs:7
    let d = util::helpers::double(r.area());
//      ^ type: u32
//                         ^ def: util/helpers.rs:2
    d
}
pub fn bad() -> u32 {
    util::secret() // ERROR private function
}
