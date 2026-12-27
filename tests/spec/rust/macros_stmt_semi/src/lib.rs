// names: $($stmt:stmt)* matching semicolon-terminated statements and empty `;` (from axum tap_inner!).
pub struct Inner {
    pub count: i32,
    pub label: &'static str,
}

pub struct Wrapper(pub Inner);

impl Wrapper {
    fn into_inner(self) -> Inner {
        self.0
    }
}

macro_rules! tap_inner {
    ($self_:ident, mut $inner:ident => { $($stmt:stmt)* }) => {{
        let mut $inner = $self_.into_inner();
        $($stmt)*;
        Wrapper($inner)
    }};
}

pub fn bump(w: Wrapper) -> i32 {
    let next = tap_inner!(w, mut this => {
        let delta = 1;
        this.count += delta;
        ;
        this.label = "ok";
    });
    let c = next.0.count;
    //  ^ type: i32
    c
}
