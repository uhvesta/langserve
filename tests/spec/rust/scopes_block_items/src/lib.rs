// names/scopes: an item in a block is visible in the whole block and hides the outer item.
pub fn f() -> u8 {
    1
}
pub fn go() -> u32 {
    let a = {
        let early = f();
//                  ^ def: 10
//          ^ type: u32
        fn f() -> u32 {
            2
        }
        early
    };
    let b = f();
//      ^ type: u8
    a + u32::from(b)
}
