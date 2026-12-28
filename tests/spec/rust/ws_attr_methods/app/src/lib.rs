// What stands in `#[arg(..)]` are methods that clap's derive calls; a macro is imported like any item.
use clap::arg;
use clap::str;
use clap::Parser;
#[derive(Parser)]
#[command(long = "x")]
//        ^ def: ../../clap/src/builder.rs:12
pub struct Cli {
    #[arg(value_name = "N", long)]
//                          ^ def: ../../clap/src/builder.rs:4
    pub name: u8,
    #[arg(long, value_name = "N")]
//              ^ def: ../../clap/src/builder.rs:7
    pub other: u8,
}
pub fn go() -> clap::Arg {
    let n: u8 = arg!(1).0;
    arg!(n)
}
pub fn name(s: &str) -> usize {
    let n = s;
    n.len() + str!()
}
