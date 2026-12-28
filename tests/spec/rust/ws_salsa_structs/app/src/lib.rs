// What `#[salsa::input]` and its like make of a struct: each field is a method that takes the database.
use salsa::Setter;
pub trait Db: salsa::Database {}

#[salsa::input]
pub struct File {
    pub text: String,
    #[returns(copy)]
    pub size: u32,
    #[returns(deref)]
    pub lines: Vec<u8>,
    #[returns(as_ref)]
    pub name: Option<String>,
}

macro_rules! key {
    ($id:ident, $loc:ident) => {
        #[salsa::interned(revisions = usize::MAX)]
        pub struct $id {
            #[returns(ref)]
            pub loc: $loc,
        }
    };
}
#[derive(Clone, PartialEq, Eq, Hash)]
pub struct Loc(pub u8);
key!(LocId, Loc);

#[salsa::interned]
pub struct Word {
    #[returns(ref)]
    pub text: String,
}

#[salsa::tracked]
pub fn parse<'db>(db: &'db dyn Db, file: File) -> Vec<u16> {
    let _ = file.size(db);
    vec![]
}
#[salsa::tracked(returns(copy))]
pub fn count<'db>(db: &'db dyn Db, file: File) -> usize {
    0
}
mod bodies {
    #[salsa::tracked] fn wide<'db>(db: &'db dyn super::Db, file: super::File) -> usize {
        "" // ERROR
    }
}

pub fn right(db: &dyn Db, f: File, id: LocId) -> u32 {
    let _: &String = f.text(db);
//                     ^ def: 7
    let _: &[u8] = f.lines(db);
    let _: Option<&String> = f.name(db);
    let _: &Vec<u16> = parse(db, f);
    let _: usize = count(db, f);
    let g = f;
    let _: LocId = LocId::new(db, Loc(1));
    let _: u8 = id.loc(db).0;
    let _: Word = Word::new(db, "x");
    let _: Word = Word::new(db, String::new());
    f.size(db) + g.size(db)
//    ^ def: 9
}
pub fn set(db: &mut dyn Db, f: File) {
    f.set_size(db).to(1);
    f.set_text(db).to(String::new());
}
pub fn wrong(db: &dyn Db, f: File, id: LocId) {
    let _: String = f.text(db); // ERROR
    let _: &u32 = f.size(db); // ERROR
    let _: Vec<u8> = f.lines(db); // ERROR
    let _: Loc = id.loc(db); // ERROR
    let _: Vec<u16> = parse(db, f); // ERROR
    let _: u8 = count(db, f); // ERROR
    let _: u8 = LocId::new(db, Loc(1)); // ERROR
}
