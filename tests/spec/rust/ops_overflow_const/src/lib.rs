// const_eval: constant evaluation errors are reported for overflow and out of range literals.
pub const A: u8 = 255 + 1; // ERROR evaluation of constant value failed
pub const B: usize = 1 - 2; // ERROR evaluation of constant value failed
pub const C: [u8; 2] = [1, 2];
pub const D: u8 = C[5]; // ERROR evaluation of constant value failed
