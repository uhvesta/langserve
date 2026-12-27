// types: `Vec<char>` and `Vec<_>` in let type annotations do not collapse to bare `Vec`.
pub fn collect_chars() -> (Vec<char>, Vec<i32>) {
    let mut ext: Vec<char> = vec![];
//               ^ type: Vec<char>
    ext.push('a');
    let xs: Vec<_> = [1i32, 2].into_iter().collect();
//          ^ type: Vec<i32>
    (ext, xs)
}
