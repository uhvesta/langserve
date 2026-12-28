pub struct Device;
impl Device {
    pub fn new(_: std::path::PathBuf) -> Result<Device, ()> {
        Ok(Device)
    }
}
impl crate::Hid for Device {
    type From = std::path::PathBuf;
    fn open(_: std::path::PathBuf) -> Option<Device> {
        Some(Device)
    }
}
