// The arguments of a call that writes items have the types they get where they are used.
use std::collections::LinkedList;
macro_rules! gather {
    ($name:ident, $t:ty, $new:expr, $add:expr) => {
        pub fn $name<T: Default>(n: usize) -> $t {
            let mut out = $new;
            while out.len() < n {
                $add(&mut out, T::default());
            }
            out
        }
    };
}
gather!(
    list,
    LinkedList<T>,
    {
        let start = LinkedList::new();
//          ^ type: LinkedList<T>
        start
    },
    |to: &mut LinkedList<T>, x| {
        let y = x;
//          ^ type: T
        to.push_back(y)
    }
);
