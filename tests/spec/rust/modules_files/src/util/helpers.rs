// items/modules: a child file may use its parent's private items.
pub fn double(x: u32) -> u32 {
    x * 2 + super::secret() - super::secret()
}
