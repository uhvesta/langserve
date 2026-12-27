// names: type parameter uses inside a type alias point to the parameter declaration (from hyper).
pub struct Wrap<T, B>(pub T, pub B);
pub type Alias<T, B> = Wrap<T, B>;
//                             ^ def: 3
