// Mirrors axum/src/routing/mod.rs:474 (`tap_inner!` with `#[cfg(...)]` on a stmt inside a closure).

macro_rules! tap_inner {
    ( $self_:ident, mut $inner:ident => { $($stmt:stmt)* } ) => {
        {
            let mut $inner = $self_.into_inner();
            $($stmt)*;
            Outer { inner: $inner }
        }
    };
}

pub struct Inner {
    pub x: i32,
}

impl Inner {
    pub fn do_it<F: Fn(i32) -> i32>(&mut self, _f: F) -> Result<(), ()> {
        Ok(())
    }
}

pub struct Outer {
    pub inner: Inner,
}

impl Outer {
    fn into_inner(self) -> Inner {
        self.inner
    }

    pub fn run(self) -> Self {
        tap_inner!(self, mut this => {
            _ = this.do_it(
//              ^ type: Inner
                #[allow(unused_mut)]
                move |mut x: i32| {
                    #[cfg(feature = "foo")]
                    let _ = x;
                    x
                }
            );
            this.x = 1;
        })
    }
}
