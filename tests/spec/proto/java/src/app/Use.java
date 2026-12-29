// Uses of generated classes lead to the .proto file and to the generated source.
package app;

import com.example.shop.v1.GetOrderRequest;
import com.example.shop.v1.Money;
import com.example.shop.v1.Order;
//                         ^ def: ../../shop/v1/shop.proto:14
import com.example.shop.v1.OrderState;
import com.example.shop.v1.ShopGrpc;
import legacy.pb.OldThingsOuterClass;

class Use extends ShopGrpc.ShopImplBase {
//                ^ def: ../../shop/v1/shop.proto:49
//                         ^ def: ../../shop/v1/shop.proto:49
//                         ^ def: ../com/example/shop/v1/ShopGrpc.java:196
  Order make(GetOrderRequest r) {
    Order.Builder b = Order.newBuilder();
    //    ^ def: ../../shop/v1/shop.proto:14
    b.setOrderId(r.getOrderId());
    //^ def: ../../shop/v1/shop.proto:16
    //^ def: ../com/example/shop/v1/Order.java:2920
    //             ^ def: ../../shop/v1/shop.proto:45
    b.setState(OrderState.SHIPPED);
    //^ def: ../../shop/v1/shop.proto:19
    //                    ^ def: ../../shop/v1/common.proto:21
    b.setKind(Order.Kind.KIND_GIFT);
    //              ^ def: ../../shop/v1/shop.proto:39
    //                   ^ def: ../../shop/v1/shop.proto:41
    b.addItems(Order.Item.newBuilder().setSku("a"));
    //^ def: ../../shop/v1/shop.proto:17
    //               ^ def: ../../shop/v1/shop.proto:32
    //                                 ^ def: ../../shop/v1/shop.proto:33
    b.putPrices("a", Money.getDefaultInstance());
    //^ def: ../../shop/v1/shop.proto:18
    b.addAllTags(java.util.List.of());
    //^ def: ../../shop/v1/shop.proto:29
    b.clearCash();
    //^ def: ../../shop/v1/shop.proto:23
    b.clearPayer();
    //^ def: ../../shop/v1/shop.proto:21
    return b.build();
  }

  int ask(Order o, OldThingsOuterClass.Thing t) {
  //                                   ^ def: ../../legacy/old_things.proto:7
    if (o.hasSwap2Nd()) return o.getItemsCount();
    //    ^ def: ../../shop/v1/shop.proto:24
    //                           ^ def: ../../shop/v1/shop.proto:17
    if (o.getPayerCase() == Order.PayerCase.CARD_NUMBER) return o.getStateValue();
    //    ^ def: ../../shop/v1/shop.proto:21
    //                            ^ def: ../../shop/v1/shop.proto:21
    //                                      ^ def: ../../shop/v1/shop.proto:22
    //                                                            ^ def: ../../shop/v1/shop.proto:19
    if (t.getExtra().getOn()) return Order.ORDER_ID_FIELD_NUMBER;
    //    ^ def: ../../legacy/old_things.proto:11
    //               ^ def: ../../legacy/old_things.proto:12
    //                                     ^ def: ../../shop/v1/shop.proto:16
    return t.getCount2X() + t.getFooBar().length() + o.getPricesOrThrow("a").getCurrencyCodeBytes().size();
    //       ^ def: ../../legacy/old_things.proto:9
    //                        ^ def: ../../legacy/old_things.proto:15
    //                                                 ^ def: ../../shop/v1/shop.proto:18
    //                                                                       ^ def: ../../shop/v1/common.proto:13
  }

  void call(ShopGrpc.ShopBlockingStub s) {
    s.getOrder(GetOrderRequest.getDefaultInstance());
    //^ def: ../../shop/v1/shop.proto:51
    Object e = OldThingsOuterClass.note;
    //                             ^ def: ../../legacy/old_things.proto:28
  }
}
