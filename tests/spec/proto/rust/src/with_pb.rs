// The same for protobuf-codegen.
use crate::pb::shop::{order, Order};
//                           ^ def: ../shop/v1/shop.proto:14
//                           ^ def: pb/shop.rs:29

fn ask(o: &mut Order) {
    o.type_ = Some(1);
    //^ def: ../shop/v1/shop.proto:26
    o.order_id = String::new();
    //^ def: ../shop/v1/shop.proto:16
    o.set_card_number(String::new());
    //^ def: ../shop/v1/shop.proto:22
    if o.has_swap_2nd() { o.clear_cash(); }
    //   ^ def: ../shop/v1/shop.proto:24
    //                      ^ def: ../shop/v1/shop.proto:23
    let _ = order::Kind::KIND_GIFT;
    //             ^ def: ../shop/v1/shop.proto:39
    //                   ^ def: ../shop/v1/shop.proto:41
    if let Some(order::Payer::CardNumber(_)) = &o.payer {}
    //                        ^ def: ../shop/v1/shop.proto:22
}
