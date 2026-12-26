// items/modules: a module and a function of the same name live side by side.
pub mod time {
    mod sleep {
        pub fn sleep() -> u8 { 1 }
    }
    pub use self::sleep::sleep;
}
use time::sleep;
//        ^ def: 4
pub fn go() -> u8 {
    sleep()
//  ^ def: 4
}
