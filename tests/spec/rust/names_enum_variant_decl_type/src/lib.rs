// types: enum variant declarations report the parent enum type `MyEnum`.
pub enum MyEnum {
    Unit,
//  ^ type: MyEnum
    Tuple(i32),
//  ^ type: MyEnum
    Struct { x: u8 },
//  ^ type: MyEnum
}

pub fn use_all(e: MyEnum) -> i32 {
    match e {
        MyEnum::Unit => 0,
        MyEnum::Tuple(n) => n,
        MyEnum::Struct { x } => x as i32,
    }
}
