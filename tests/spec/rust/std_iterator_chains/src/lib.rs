// types/closure and associated types: element types flow through adapter chains.
use std::collections::HashMap;
pub fn go(words: &[String]) {
    let lens: Vec<(usize, usize)> = words.iter().map(String::len).enumerate().collect();
    let total: usize = lens.iter().map(|&(_, n)| n).sum();
//      ^ type: usize
    let mut by = HashMap::new();
//          ^ type: HashMap<Option<char>, Vec<&String>>
    for w in words {
        by.entry(w.chars().next()).or_insert_with(Vec::new).push(w);
    }
    let z = words.iter().zip(1u8..).filter(|(_, i)| *i > 1).last();
//      ^ type: Option<(&String, u8)>
    let f = words.iter().fold(0i64, |acc, w| acc + w.len() as i64);
//      ^ type: i64
}
