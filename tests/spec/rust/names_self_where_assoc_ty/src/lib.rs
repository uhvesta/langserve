// types: `Self: WritePragma` where-clause resolves `Self::Argument<'a>` in `impl Into<Self::Argument<'a>>`.
pub trait WritePragma {
    type Argument<'a>;
}

pub trait ConnectionPragma {
    fn set<'a>(argument: impl Into<Self::Argument<'a>>)
//             ^ type: impl Into<<Self as WritePragma>::Argument>
    where
        Self: WritePragma,
    {
        let _ = argument;
    }
}
