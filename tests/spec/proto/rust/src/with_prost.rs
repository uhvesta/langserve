// Uses of what prost and tonic make lead to the .proto file and to the generated source.
use crate::legacy::{Color, Thing};
//                  ^ def: ../legacy/old_things.proto:22
use crate::shop::v1::order::{self, item::Deep, Kind, Payer};
//                                       ^ def: ../shop/v1/shop.proto:36
//                                                   ^ def: ../shop/v1/shop.proto:21
use crate::shop::v1::shop_client::ShopClient;
//                                ^ def: ../shop/v1/shop.proto:49
use crate::shop::v1::shop_server::Shop;
//                                ^ def: ../shop/v1/shop.proto:49
use crate::shop::v1::{GetOrderRequest, Money, Order, OrderState};
//                                            ^ def: ../shop/v1/shop.proto:14
//                                            ^ def: gen/shop.v1.rs:46
//                                     ^ def: ../shop/v1/common.proto:11

fn make(r: GetOrderRequest) -> Order {
    let _ = Deep { on: true };
    //             ^ def: ../shop/v1/shop.proto:36
    Order {
        order_id: r.order_id,
        //^ def: ../shop/v1/shop.proto:16
        //          ^ def: ../shop/v1/shop.proto:45
        items: vec![order::Item { sku: String::new(), count: 1, price: None, deep: None }],
        //^ def: ../shop/v1/shop.proto:17
        //                 ^ def: ../shop/v1/shop.proto:32
        //                                                      ^ def: ../shop/v1/shop.proto:35
        state: OrderState::Shipped as i32,
        //                 ^ def: ../shop/v1/common.proto:21
        kind: Kind::Gift as i32,
        //          ^ def: ../shop/v1/shop.proto:41
        payer: Some(Payer::Swap2nd(order::Item::default())),
        //^ def: ../shop/v1/shop.proto:21
        //                 ^ def: ../shop/v1/shop.proto:24
        r#type: Some(1),
        //^ def: ../shop/v1/shop.proto:26
        ..Default::default()
    }
}

fn ask(o: &Order, t: &Thing, m: &Money) -> i32 {
    if let Some(Payer::CardNumber(_)) = &o.payer { return t.count_2x.unwrap_or(0); }
    //                 ^ def: ../shop/v1/shop.proto:22
    //                                     ^ def: ../shop/v1/shop.proto:21
    //                                                      ^ def: ../legacy/old_things.proto:9
    if t.foo_bar.is_some() { return Color::Green as i32 + m.units as i32; }
    //   ^ def: ../legacy/old_things.proto:15
    //                                     ^ def: ../legacy/old_things.proto:24
    //                                                      ^ def: ../shop/v1/common.proto:14
    0
}

async fn call<S: Shop>(mut c: ShopClient<tonic::transport::Channel>, s: S) {
    let _ = c.get_order(GetOrderRequest::default()).await;
    //        ^ def: ../shop/v1/shop.proto:51
    //        ^ def: gen/shop.v1.rs:247
    let _ = s.get_order(tonic::Request::new(GetOrderRequest::default())).await;
    //        ^ def: ../shop/v1/shop.proto:51
}
