// names: repeated local glob imports inside one body resolve without hanging.
pub fn go() -> Result<i32, i32> {
    {
        use std::result::Result::*;
        let _: Result<i32, i32> = Ok(0);
    }
    {
        use std::result::Result::*;
        let _: Result<i32, i32> = Ok(0);
    }
    {
        use std::result::Result::*;
        let _: Result<i32, i32> = Ok(0);
    }
    {
        use std::result::Result::*;
        let _: Result<i32, i32> = Ok(0);
    }
    {
        use std::result::Result::*;
        let _: Result<i32, i32> = Ok(0);
    }
    {
        use std::result::Result::*;
        let _: Result<i32, i32> = Ok(0);
    }
    {
        use std::result::Result::*;
        let _: Result<i32, i32> = Ok(0);
    }
    {
        use std::result::Result::*;
        let _: Result<i32, i32> = Ok(0);
    }
    {
        use std::result::Result::*;
        let _: Result<i32, i32> = Ok(0);
    }
    {
        use std::result::Result::*;
        Ok(1i32)
    }
}
