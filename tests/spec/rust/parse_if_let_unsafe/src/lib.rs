// The head of an `if let` may hold `unsafe { .. }`: what it binds is there in the block after it alone.
pub struct W {
    pub waker: Cell,
}
pub struct Cell(Option<u8>);
impl Cell {
    pub fn with_mut<R>(&self, f: impl FnOnce(*mut Option<u8>) -> R) -> R {
        f(&self.0 as *const _ as *mut _)
    }
}
pub fn a(list: &mut Vec<W>, out: &mut Vec<u8>) {
    'outer: loop {
        while out.len() < 9 {
            match list.pop() {
                Some(waiter) => {
                    let waiter = unsafe { &*(&waiter as *const W) };
                    if let Some(waker) =
                        unsafe { waiter.waker.with_mut(|waker| (*waker).take()) }
                    {
                        out.push(waker);
                        //       ^ type: u8
                    }
                    if let Some(_) =
                        unsafe { waiter.waker.with_mut(|waker| (*waker).take()) }
                    {
                        out.push(waker); // ERROR only the closure had it
                    }
                }
                None => break 'outer,
            }
        }
    }
}
pub fn b(list: &mut Vec<W>, out: &mut Vec<u8>) {
    'inner: while out.len() < 9 {
        let _n = match list.last() {
            Some(_) => 1,
            None => break 'inner,
        };
        let waiter = list.pop().unwrap();
        while let Some(waker) =
            unsafe { waiter.waker.with_mut(|waker| (*waker).take()) }
        {
            out.push(waker);
        }
    }
}
