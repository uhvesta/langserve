// items/traits: supertraits may not form a cycle.
pub trait A: B {} // ERROR cycle detected
pub trait B: A {}
