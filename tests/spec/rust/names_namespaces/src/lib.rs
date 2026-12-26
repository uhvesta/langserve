// names/namespaces: one spelling in the type, value, macro, lifetime and label namespaces.
pub struct Foo(pub u32);
macro_rules! Foo {
    () => {
        7u8
    };
}
pub fn example<'Foo>(f: &'Foo Foo) -> u32 {
    let ctor = Foo;
//             ^ def: 2
    let m = Foo!();
//      ^ type: u8
    let made = ctor(u32::from(m));
//      ^ type: Foo
    'Foo: loop {
        let again: &'Foo Foo = f;
        break 'Foo again.0 + made.0;
    }
}
