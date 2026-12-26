// type-coercions, Deref: smart pointers reach str, slice and inner methods.
use std::borrow::Cow;
use std::rc::Rc;
use std::sync::Arc;
pub fn go(a: Rc<String>, b: Arc<Vec<u8>>, c: Cow<'_, str>, d: Box<Option<u8>>) {
    let w = a.split_whitespace().next();
//      ^ type: Option<&str>
    let l = b.iter().copied().max();
//      ^ type: Option<u8>
    let u = c.to_uppercase();
//      ^ type: String
    let o = d.map(|x| x > 1);
//      ^ type: Option<bool>
    let r = Rc::clone(&a);
//      ^ type: Rc<String>
    let s: &str = &r;
}
