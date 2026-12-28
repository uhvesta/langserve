// accepted: what a type derives counts however long its attributes are.
#[derive(PartialEq, Eq, Hash, PartialOrd, Ord, Copy, Clone)]
#[cfg_attr(
    any(all(feature = "archive", target_os = "none"), all(feature = "archive", target_os = "uefi")),
    derive(Archive, Deserialize, Serialize),
    archive(compare(PartialEq, PartialOrd)),
    archive_attr(derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Debug, Hash))
)]
#[cfg_attr(
    all(feature = "archive", target_os = "none"),
    archive(check_bytes, bound(serialize = "__S: Serializer", deserialize = "__D: Deserializer"))
)]
pub struct Date {
    pub days: i32,
}

fn least<T: Ord>(a: T, b: T) -> T {
    if a < b { a } else { b }
}
pub fn first(a: Date, b: Date) -> Date {
    least(a, b)
}
