// expressions/method-call: cloning a shared pointer gives the pointer, not what it points to.
use std::rc::Rc;
use std::sync::Arc;
pub fn go() {
    let a = Arc::new(1u8);
    let b = a.clone();
    let _x = b;
//           ^ type: Arc<u8>
    let c = Rc::new(());
    let d = c.clone();
    let _y = d;
//           ^ type: Rc<()>
}
