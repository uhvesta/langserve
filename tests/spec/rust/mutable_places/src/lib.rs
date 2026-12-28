// place expressions: what is written or borrowed for writing is a mutable binding or behind a mutable pointer.
use std::cell::{Cell, RefCell};
use std::io::{Read, Write};
use std::rc::Rc;
use std::sync::Mutex;
pub struct P {
    pub a: u8,
    pub v: Vec<u8>,
    pub b: Box<u8>,
}
pub struct Holds<'a> {
    pub p: &'a mut P,
    pub raw: *mut P,
}
impl P {
    pub fn set(&mut self) {
        self.a = 1;
        self.v.push(1);
        *self.b = 2;
        self.v[0] = 3;
    }
    pub fn own(mut self) -> P {
        self.a = 2;
        self
    }
    pub fn bad(&self) {
        self.a = 1; // ERROR behind a & reference
        self.v.push(1); // ERROR behind a & reference
    }
    pub fn bad_own(self) {
        self.set(); // ERROR not declared mutable
    }
}
pub fn holds(h: Holds, o: Option<&mut P>, w: &mut dyn Write, boxed: Box<&mut P>) {
    h.p.a = 1;
    h.p.set();
    h.p.v[0] += 1;
    unsafe {
        (*h.raw).a = 1;
    }
    if let Some(p) = o {
        p.set();
        p.a += 1;
    }
    let _ = w.write(&[1]);
    boxed.a = 1;
}
pub fn cells(c: &Cell<u8>, r: &RefCell<Vec<u8>>, m: &Mutex<Vec<u8>>, rc: Rc<RefCell<P>>) {
    c.set(1);
    r.borrow_mut().push(1);
    m.lock().unwrap().push(1);
    rc.borrow_mut().a = 1;
    *r.borrow_mut() = vec![];
    let mut g = m.lock().unwrap();
    g.push(2);
}
pub fn late(n: u8) -> u8 {
    let x;
    if n > 1 {
        x = 1;
    } else {
        x = 2;
    }
    let (mut a, b) = (x, x);
    a += b;
    for mut i in 0..n {
        i += 1;
        a += i;
    }
    let r = &mut a;
    *r = 1;
    *r += 1;
    a
}
pub fn matched(o: &mut Option<P>, mut t: (u8, P)) {
    match o {
        Some(P { a, v, .. }) => {
            *a = 1;
            v.push(*a);
        }
        None => {}
    }
    t.1.a = 1;
    t.0 = 1;
    if let Some(ref mut p) = *o {
        p.a = 1;
    }
    let slice = &mut t.1.v[..];
    slice[0] = 1;
    for x in slice.iter_mut() {
        *x = 1;
    }
}
pub fn reads(mut f: &[u8], out: &mut Vec<u8>) {
    let _ = f.read_to_end(out);
    let done = |v: &mut Vec<u8>| v.push(1);
    done(out);
}
pub static COUNT: u8 = 0;
pub static mut OPEN: u8 = 0;
pub fn statics() {
    unsafe {
        OPEN = 1;
    }
    COUNT = 1; // ERROR immutable static
}
pub fn bad_guard(m: &Mutex<Vec<u8>>, rc: Rc<P>) {
    let g = m.lock().unwrap();
    g.push(1); // ERROR not declared mutable
    let b = Box::new(1u8);
    *b = 2; // ERROR not declared mutable
    let t = (1u8, 2u8);
    t.0 = 3; // ERROR not declared mutable
}
pub fn bad_iter(v: Vec<u8>) {
    let it = v.iter();
    it.next(); // ERROR not declared mutable
    for x in v.iter() {
        *x = 1; // ERROR behind a & reference
    }
    let s = String::new();
    s = String::new(); // ERROR assigned twice
}
pub fn unreached(x: P) {
    return;
    #[allow(unreachable_code)]
    {
        x.a = 1;
    }
}
