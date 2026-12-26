// expressions/method-call: a guard has no `clone_from` of its own, so it is the content's.
use std::sync::Mutex;
pub fn set(m: &Mutex<Option<String>>, s: &str) -> Option<String> {
    m.lock().unwrap().clone_from(&Some(s.to_string()));
    let old = m.lock().unwrap().take();
//      ^ type: Option<String>
    old
}
