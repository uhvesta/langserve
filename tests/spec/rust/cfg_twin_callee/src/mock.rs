pub struct Device;
impl Device {
    pub fn new(_: &'static str) -> Result<Device, ()> {
        Ok(Device)
    }
}
