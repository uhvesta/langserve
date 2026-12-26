// names/scopes: labels shadow, the for iterator sees only the outer one, items hide them.
pub fn go() -> u32 {
    let mut n = 0;
    'a: for _ in 0..3 {
        'a: for _ in {
            n += 1;
            0..2
        } {
            break 'a;
        }
        n += 10;
    }
    n
}
pub fn bad() {
    'out: loop {
        fn inner() {
            loop {
                break 'out; // ERROR use of undeclared label
            }
        }
        inner();
        break 'out;
    }
}
