// use-declarations: a glob re-export brings the exported macros too, which never say `pub`.
use front::*;
pub fn go() -> u8 {
    let a = front::arg!(1);
    //  ^ type: Arg
    let b = arg!(2);
    //  ^ type: Arg
    a.get() + b.get()
}
pub fn bad() {
    front::kept(); // ERROR a private function is not brought
}
