// variables: a variable must be assigned on every path before use; an immutable one only once.
pub fn ok(c: bool) -> u8 {
    let x;
    let y: u8;
    if c {
        x = 1u8;
        y = 2;
    } else {
        return 0;
    }
    let z;
    loop {
        z = x + y;
        break;
    }
    z
}
pub fn maybe(c: bool) -> u8 {
    let x;
    if c {
        x = 1u8;
    }
    x // ERROR possibly uninitialized
}
pub fn twice() {
    let x;
    x = 1;
    x = 2; // ERROR cannot assign twice to immutable variable
}
pub fn in_loop() {
    let x;
    loop {
        x = 1; // ERROR cannot assign twice to immutable variable
    }
}
