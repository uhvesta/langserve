import datetime

from shop.v1 import common_pb2 as _common_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Order(_message.Message):
    __slots__ = ("order_id", "items", "prices", "state", "card_number", "cash", "swap_2nd", "type", "created_at", "kind", "tags")
    class Kind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        KIND_UNSPECIFIED: _ClassVar[Order.Kind]
        KIND_GIFT: _ClassVar[Order.Kind]
    KIND_UNSPECIFIED: Order.Kind
    KIND_GIFT: Order.Kind
    class PricesEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: _common_pb2.Money
        def __init__(self, key: _Optional[str] = ..., value: _Optional[_Union[_common_pb2.Money, _Mapping]] = ...) -> None: ...
    class Item(_message.Message):
        __slots__ = ("sku", "count", "price", "deep")
        class Deep(_message.Message):
            __slots__ = ("on",)
            ON_FIELD_NUMBER: _ClassVar[int]
            on: bool
            def __init__(self, on: _Optional[bool] = ...) -> None: ...
        SKU_FIELD_NUMBER: _ClassVar[int]
        COUNT_FIELD_NUMBER: _ClassVar[int]
        PRICE_FIELD_NUMBER: _ClassVar[int]
        DEEP_FIELD_NUMBER: _ClassVar[int]
        sku: str
        count: int
        price: _common_pb2.Money
        deep: Order.Item.Deep
        def __init__(self, sku: _Optional[str] = ..., count: _Optional[int] = ..., price: _Optional[_Union[_common_pb2.Money, _Mapping]] = ..., deep: _Optional[_Union[Order.Item.Deep, _Mapping]] = ...) -> None: ...
    ORDER_ID_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    PRICES_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    CARD_NUMBER_FIELD_NUMBER: _ClassVar[int]
    CASH_FIELD_NUMBER: _ClassVar[int]
    SWAP_2ND_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    order_id: str
    items: _containers.RepeatedCompositeFieldContainer[Order.Item]
    prices: _containers.MessageMap[str, _common_pb2.Money]
    state: _common_pb2.OrderState
    card_number: str
    cash: _common_pb2.Money
    swap_2nd: Order.Item
    type: int
    created_at: _timestamp_pb2.Timestamp
    kind: Order.Kind
    tags: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, order_id: _Optional[str] = ..., items: _Optional[_Iterable[_Union[Order.Item, _Mapping]]] = ..., prices: _Optional[_Mapping[str, _common_pb2.Money]] = ..., state: _Optional[_Union[_common_pb2.OrderState, str]] = ..., card_number: _Optional[str] = ..., cash: _Optional[_Union[_common_pb2.Money, _Mapping]] = ..., swap_2nd: _Optional[_Union[Order.Item, _Mapping]] = ..., type: _Optional[int] = ..., created_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., kind: _Optional[_Union[Order.Kind, str]] = ..., tags: _Optional[_Iterable[str]] = ...) -> None: ...

class GetOrderRequest(_message.Message):
    __slots__ = ("order_id",)
    ORDER_ID_FIELD_NUMBER: _ClassVar[int]
    order_id: str
    def __init__(self, order_id: _Optional[str] = ...) -> None: ...

class WatchRequest(_message.Message):
    __slots__ = ("kind",)
    KIND_FIELD_NUMBER: _ClassVar[int]
    kind: Order.Kind
    def __init__(self, kind: _Optional[_Union[Order.Kind, str]] = ...) -> None: ...
