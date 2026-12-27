pub trait Frag {
    #[diesel_derives::__diesel_public_if(feature = "extra")]
    fn is_noop(&self) -> Result<bool, ()> {
        Ok(false)
    }
}

pub fn check<F: Frag>(f: &F) -> Result<(), ()> {
    let b = f.is_noop()?;
//      ^ type: bool
    let _ = b;
    Ok(())
}
