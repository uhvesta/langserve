// types/numeric, literals: unsuffixed numbers take their type from uses, else i32 and f64.
pub fn want(_: u64) {}
pub fn go() {
    let a = 1;
//      ^ type: i32
    let b = 2;
    want(b);
//       ^ type: u64
    let c = 1.5;
//      ^ type: f64
    let d = 2.0;
    let e: f32 = d * 2.0;
//      ^ type: f32
    let mut v = Vec::new();
//          ^ type: Vec<i16>
    let x = 3;
    v.push(x);
    v.push(4i16);
    let big = 1 << 40u8;
//      ^ type: i64
    let _: i64 = big;
}
