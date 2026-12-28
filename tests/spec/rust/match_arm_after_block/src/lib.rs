// expressions/match: an arm whose body is a block needs no comma, so what follows is the next arm,
// also where it opens with a path and `(`, `[`, `&`, `-` or `|`.
pub struct Point {
    pub x: i64,
}
pub fn call(v: &[Point]) -> i64 {
    match v.first() {
        None => {}
        Some(first) => {
            return first.x;
//                 ^^^^^ type: &Point
        }
    }
    match (v.len(), 1u8) {
        (0, _) => {}
        (n, k) => {
            let _ = (n, k);
//                   ^ type: usize
        }
    }
    match v {
        [] => {}
        [one, ..] => {
            let _ = one;
//                  ^^^ type: &Point
        }
    }
    match &v.len() {
        0 => {}
        &m => {
            let _ = m;
//                  ^ type: usize
        }
    }
    match 5i8 {
        0 => {}
        -1 => {}
        | s => {
            let _ = s;
//                  ^ type: i8
        }
    }
    0
}
pub fn method(k: usize) -> usize {
    match k {
        1 => { 3 }.min(4),
        n => n,
//           ^ type: usize
    }
}
pub fn bad(v: Option<Point>) {
    match v {
        None => {}
        Some(p) => {
            let _: u8 = p.x; // ERROR mismatched types
        }
    }
}
