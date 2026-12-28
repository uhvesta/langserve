pub struct Device;
impl Device {
    pub fn new(_: &'static str) -> Result<Device, ()> {
        Ok(Device)
    }
}
impl crate::Hid for Device {
    type From = &'static str;
    fn open(_: &'static str) -> Option<Device> {
        Some(Device)
    }
}
