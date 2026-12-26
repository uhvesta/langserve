// macros-by-example: a macro that shadows the locals it is given with pinned references to them.
use std::pin::{pin, Pin};

macro_rules! hold {
    ($($x:ident),*) => { $(
        let mut $x = $x;
        #[allow(unused_mut)]
        let mut $x = unsafe { Pin::new_unchecked(&mut $x) };
    )* };
}

pub fn go() {
    let a = 1u8;
    hold!(a);
    let b = a.as_mut();
//          ^ def: 14
    let _x = b;
//           ^ type: Pin<&mut u8>
    let mut c = pin!(2u16);
    let d = c.as_mut();
    let _y = d;
//           ^ type: Pin<&mut u16>
}
