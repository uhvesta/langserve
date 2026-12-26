// items/type-aliases: an alias may not name itself, directly or through another.
pub type A = Vec<A>; // ERROR cycle detected
