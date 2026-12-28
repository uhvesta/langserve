// The package's own tests know its library by the name `[lib]` gives.
use gadget::Wheel;
pub fn size(w: Wheel) -> u8 {
    let v = gadget::wheel();
    v.size + w.size
}
