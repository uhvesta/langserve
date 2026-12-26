// items/unions: a field that may need dropping is rejected unless wrapped in ManuallyDrop.
pub union V {
    pub s: std::mem::ManuallyDrop<String>,
    pub n: u8,
}
pub union W {
    pub s: String, // ERROR unions cannot contain fields that may need dropping
}
