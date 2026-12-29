# Uses of generated classes lead to the .proto file and to the generated source.
from shop.v1 import shop_pb2, shop_pb2_grpc
from shop.v1.common_pb2 import Money, SHIPPED
#                              ^ def: shop/v1/common.proto:11
#                                     ^ def: shop/v1/common.proto:21
from legacy import old_things_pb2 as old


class Service(shop_pb2_grpc.ShopServicer):
#                           ^ def: shop/v1/shop.proto:49
#                           ^ def: shop/v1/shop_pb2_grpc.py:56
    def GetOrder(self, request, context):
        o = shop_pb2.Order(order_id="1", state=SHIPPED)
        #            ^ def: shop/v1/shop.proto:14
        #            ^ def: shop/v1/shop_pb2.pyi:14
        #                  ^ def: shop/v1/shop.proto:16
        #                                ^ def: shop/v1/shop.proto:19
        o.items.append(shop_pb2.Order.Item(sku="a", price=Money(units=1)))
        # ^ def: shop/v1/shop.proto:17
        #                             ^ def: shop/v1/shop.proto:32
        #                                  ^ def: shop/v1/shop.proto:33
        #                                           ^ def: shop/v1/shop.proto:35
        #                                                       ^ def: shop/v1/common.proto:14
        o.kind = shop_pb2.Order.KIND_GIFT
        # ^ def: shop/v1/shop.proto:28
        #                       ^ def: shop/v1/shop.proto:41
        print(shop_pb2.Order.Kind.KIND_GIFT, o.swap_2nd.deep.on)
        #                    ^ def: shop/v1/shop.proto:39
        #                         ^ def: shop/v1/shop.proto:41
        #                                      ^ def: shop/v1/shop.proto:24
        #                                               ^ def: shop/v1/shop.proto:37
        #                                                    ^ def: shop/v1/shop.proto:36
        if o.HasField("cash") or o.WhichOneof("payer"):
        #             ^ def: shop/v1/shop.proto:23
        #                                     ^ def: shop/v1/shop.proto:21
            o.ClearField("card_number")
            #            ^ def: shop/v1/shop.proto:22
        return o


def ask(channel, t: old.Thing):
#                       ^ def: legacy/old_things.proto:7
    shop_pb2_grpc.ShopStub(channel).WatchOrders(shop_pb2.WatchRequest())
    #             ^ def: shop/v1/shop.proto:49
    #                               ^ def: shop/v1/shop.proto:52
    #                                                    ^ def: shop/v1/shop.proto:46
    print(shop_pb2.Order.ORDER_ID_FIELD_NUMBER, t.count_2x, old.GREEN, old.note)
    #                    ^ def: shop/v1/shop.proto:16
    #                                             ^ def: legacy/old_things.proto:9
    #                                                           ^ def: legacy/old_things.proto:24
    #                                                                      ^ def: legacy/old_things.proto:28
