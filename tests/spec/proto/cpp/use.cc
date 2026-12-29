// Uses of what protoc makes for C++ lead to the .proto file and to the generated source.
#include "legacy/old_things.pb.h"
#include "shop/v1/shop.pb.h"

using shop::v1::Order;
//              ^ def: shop/v1/shop.proto:14

int make(Order& o, const legacy::pb::Thing& t) {
//       ^ def: shop/v1/shop.proto:14
//       ^ def: shop/v1/shop.pb.h:966
//                                   ^ def: legacy/old_things.proto:7
  o.set_order_id("1");
  //^ def: shop/v1/shop.proto:16
  o.mutable_cash()->set_units(o.items_size());
  //^ def: shop/v1/shop.proto:23
  //                ^ def: shop/v1/common.proto:14
  //                            ^ def: shop/v1/shop.proto:17
  shop::v1::Order_Item* i = o.add_items();
  //        ^ def: shop/v1/shop.proto:32
  //                          ^ def: shop/v1/shop.proto:17
  Order::Item other;
  //     ^ def: shop/v1/shop.proto:32
  other.mutable_deep()->set_on(true);
  //    ^ def: shop/v1/shop.proto:37
  //                    ^ def: shop/v1/shop.proto:36
  o.set_kind(shop::v1::Order_Kind_KIND_GIFT);
  //^ def: shop/v1/shop.proto:28
  //                   ^ def: shop/v1/shop.proto:41
  o.set_kind(Order::KIND_GIFT);
  //                ^ def: shop/v1/shop.proto:41
  o.set_state(shop::v1::SHIPPED);
  //                    ^ def: shop/v1/common.proto:21
  if (o.payer_case() == Order::kSwap2Nd && o.has_swap_2nd()) o.clear_payer();
  //    ^ def: shop/v1/shop.proto:21
  //                           ^ def: shop/v1/shop.proto:24
  //                                         ^ def: shop/v1/shop.proto:24
  //                                                           ^ def: shop/v1/shop.proto:21
  i->Clear();
  return t.count_2x() + t.foobar().size() + t.extra().on() + Order::kOrderIdFieldNumber;
  //       ^ def: legacy/old_things.proto:9
  //                      ^ def: legacy/old_things.proto:15
  //                                          ^ def: legacy/old_things.proto:11
  //                                                  ^ def: legacy/old_things.proto:12
  //                                                                ^ def: shop/v1/shop.proto:16
}
