// types: nested fn-def item inside `Map<IntoIter<i32>, fn(i32) -> i64 {conv}>` preserves function item name.
pub fn conv(x: i32) -> i64 {
    x as i64
}

pub fn make(xs: Vec<i32>) -> Box<dyn Iterator<Item = i64>> {
    let it = xs.into_iter().map(conv);
//      ^ type: Map<IntoIter<i32>, fn(i32) -> i64 {conv}>
    Box::new(it)
}
