// types/closure: two closures never share a type unless both become fn pointers.
pub fn go(flag: bool) -> u8 {
    let f: fn() -> u8 = if flag { || 1 } else { || 2 };
    let g: Box<dyn Fn() -> u8> = if flag {
        Box::new(move || f())
    } else {
        Box::new(|| 3)
    };
    g()
}
pub fn bad(a: u8, flag: bool) -> u8 {
    let f = if flag { move || a } else { move || a + 1 }; // ERROR incompatible closure types
    f()
}
