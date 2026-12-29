// Uses of generated names lead to the .proto file and to the generated source.
package use

import (
	"context"

	"example.com/shop/gen/legacypb"
	"example.com/shop/gen/shopv1"
)

type server struct {
	shopv1.UnimplementedShopServer
	//     ^ def: ../shop/v1/shop.proto:49
	//     ^ def: ../gen/shopv1/shop_grpc.pb.go:107
}

func (server) GetOrder(ctx context.Context, r *shopv1.GetOrderRequest) (*shopv1.Order, error) {
//                                                    ^ def: ../shop/v1/shop.proto:45
//                                                                              ^ def: ../shop/v1/shop.proto:14
//                                                                              ^ def: ../gen/shopv1/shop.pb.go:72
	return &shopv1.Order{
		OrderId: r.GetOrderId(),
		//^ def: ../shop/v1/shop.proto:16
		//         ^ def: ../shop/v1/shop.proto:45
		Kind: shopv1.Order_KIND_GIFT,
		//           ^ def: ../shop/v1/shop.proto:41
		//           ^ def: ../gen/shopv1/shop.pb.go:29
		State: shopv1.OrderState_SHIPPED,
		//            ^ def: ../shop/v1/common.proto:21
		Payer: &shopv1.Order_CardNumber{CardNumber: "1"},
		//^ def: ../shop/v1/shop.proto:21
		//             ^ def: ../shop/v1/shop.proto:22
		//                              ^ def: ../shop/v1/shop.proto:22
		Items: []*shopv1.Order_Item{{Deep: &shopv1.Order_Item_Deep{On: true}}},
		//               ^ def: ../shop/v1/shop.proto:32
		//                           ^ def: ../shop/v1/shop.proto:37
		//                                         ^ def: ../shop/v1/shop.proto:36
		//                                                         ^ def: ../shop/v1/shop.proto:36
	}, nil
}

func ask(c shopv1.ShopClient, o *shopv1.Order, t *legacypb.Thing) {
//                ^ def: ../shop/v1/shop.proto:49
	_, _ = c.GetOrder(context.Background(), nil)
	//       ^ def: ../shop/v1/shop.proto:51
	//       ^ def: ../gen/shopv1/shop_grpc.pb.go:34
	_ = shopv1.NewShopClient
	//         ^ def: ../shop/v1/shop.proto:49
	_ = shopv1.Shop_WatchOrders_FullMethodName
	//         ^ def: ../shop/v1/shop.proto:52
	_ = o.GetSwap_2Nd()
	//    ^ def: ../shop/v1/shop.proto:24
	_ = o.GetPayer()
	//    ^ def: ../shop/v1/shop.proto:21
	_ = o.CreatedAt
	//    ^ def: ../shop/v1/shop.proto:27
	_ = t.Count_2X
	//    ^ def: ../legacy/old_things.proto:9
	_ = t.Extra.GetOn()
	//    ^ def: ../legacy/old_things.proto:11
	//          ^ def: ../legacy/old_things.proto:12
	_ = legacypb.Color_GREEN
	//           ^ def: ../legacy/old_things.proto:24
	_ = legacypb.E_Note
	//           ^ def: ../legacy/old_things.proto:28
	_ = legacypb.Default_Thing_Name
	//           ^ def: ../legacy/old_things.proto:8
	o.Reset()
	//^ def: ../gen/shopv1/shop.pb.go:95
}
