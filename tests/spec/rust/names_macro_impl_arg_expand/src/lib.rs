// names: macro-expanded impl block using $( $args:tt )* for generic bounds (from rayon).
use std::collections::BTreeMap;
pub struct IntoIter<K, V>(pub Vec<(K, V)>);
pub trait IntoPar {
    type Iter;
    fn into_par(self) -> Self::Iter;
}
macro_rules! into_par_vec {
    ($t:ty => $iter:ty, impl $( $args:tt )*) => {
        impl $( $args )* IntoPar for $t {
            type Iter = $iter;
            fn into_par(self) -> $iter { IntoIter(self.into_iter().collect()) }
        }
    };
}
into_par_vec! {
    BTreeMap<K, V> => IntoIter<K, V>,
    impl<K: Ord + Send, V: Send>
}
pub fn go() -> IntoIter<i32, char> {
    let m = BTreeMap::from([(1, 'a')]);
    let it = m.into_par();
//      ^ type: IntoIter<i32, char>
    it
}
