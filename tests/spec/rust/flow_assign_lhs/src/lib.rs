// expressions/operator, assignment: destructuring assignment and non-place expressions.
pub fn ok() -> u8 {
    let (mut a, mut b, mut c) = (0u8, 1u8, [0u8; 2]);
    (a, b) = (b, a);
    [a, b] = c;
    (c[0], _) = (a, b);
    a + c[0]
}
pub fn bad(x: u8) {
    x + 1 = 2; // ERROR invalid left-hand side of assignment
}
