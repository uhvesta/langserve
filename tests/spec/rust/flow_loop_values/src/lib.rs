// expressions/loop: break with a value in loop and labeled blocks; types join across breaks.
pub fn go(v: &[u8]) {
    let a = 'outer: loop {
//      ^ type: u64
        for x in v {
            if *x > 1 {
                break 'outer 1u64;
            }
        }
        break 2;
    };
    let b = 'blk: {
//      ^ type: &str
        if v.is_empty() {
            break 'blk "empty";
        }
        "full"
    };
    let mut n = 0;
    let c = while n < 3 {
//      ^ type: ()
        n += 1;
    };
}
