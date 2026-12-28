pub trait Step {}
macro_rules! impl_step {
    ($($ty:ty),*) => {
        $( impl Step for $ty {} )*
    };
}
impl_step!(usize, i32);
