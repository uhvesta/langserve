// Without the generated files, the names that would be in them lead to the .proto file, and none is reported.
pub mod shop {
    pub mod v1 {
        tonic::include_proto!("shop.v1");
    }
}
pub mod legacy {
    include!(concat!(env!("OUT_DIR"), "/legacy.pb.rs"));
}
mod with_prost;
