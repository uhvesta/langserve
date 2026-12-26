#[derive(Clone, Copy)]
pub struct Span(u32);
pub trait IntoSpans<S> { fn into_spans(self) -> S; }
impl IntoSpans<Span> for Span { fn into_spans(self) -> Span { self } }
macro_rules! define_keywords {
    ($($token:literal pub struct $name:ident)*) => {
        $(
            #[doc = concat!('`', $token, '`')]
            pub struct $name { pub span: Span }

            #[doc(hidden)]
            #[allow(non_snake_case)]
            pub fn $name<S: IntoSpans<Span>>(span: S) -> $name {
                $name { span: span.into_spans() }
            }
            impl $name { pub fn show(&self) -> u32 { self.span.0 } }
        )*
    };
}
define_keywords! {
    "unsafe" pub struct Unsafe
    "dyn" pub struct Dyn
}
pub trait Spanned { fn span(&self) -> Span; }
impl<T: Copy + Into<Span>> Spanned for T { fn span(&self) -> Span { (*self).into() } }
pub fn f(u: Unsafe, d: &Dyn) -> (Span, Span) { (u.span, d.span) }
