// Private `use` imports in a module must not be re-exported via `pub use m::*`
// or `m::Name` paths, shadowing a `pub use` that comes later in the same module.
// Mirrors diesel's `dsl -> helper_types -> (private use query_dsl::*) vs (pub use expression::helper_types::*)`.

mod inner {
    pub struct Target;
}

mod leak {
    use crate::inner::*;
    pub struct Other;
}

pub mod aliases {
    pub type Target = crate::inner::Target;
}

pub mod helper_types {
    use crate::leak::*;
    pub use crate::aliases::*;
}

pub mod dsl {
    pub use crate::helper_types::*;
}

pub fn use_alias() -> dsl::Target {
//                         ^ def: src/lib.rs:15
    inner::Target
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::inner::Target as LocalTarget;

    mod nested {
        use super::*;
        pub fn ok() -> LocalTarget {
//                     ^ def: src/lib.rs:6
            crate::inner::Target
        }
    }

    mod deep {
        use crate::tests::*;
        pub fn ok_via_crate() -> LocalTarget {
//                               ^ def: src/lib.rs:6
            crate::inner::Target
        }
    }
}
