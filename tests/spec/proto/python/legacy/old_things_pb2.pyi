from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf.internal import python_message as _python_message
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Color(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    RED: _ClassVar[Color]
    GREEN: _ClassVar[Color]
RED: Color
GREEN: Color
NOTE_FIELD_NUMBER: _ClassVar[int]
note: _descriptor.FieldDescriptor

class Thing(_message.Message):
    __slots__ = ("name", "count_2x", "colors", "extra", "FooBar")
    Extensions: _python_message._ExtensionDict
    class Extra(_message.Message):
        __slots__ = ("on",)
        ON_FIELD_NUMBER: _ClassVar[int]
        on: bool
        def __init__(self, on: _Optional[bool] = ...) -> None: ...
    NAME_FIELD_NUMBER: _ClassVar[int]
    COUNT_2X_FIELD_NUMBER: _ClassVar[int]
    COLORS_FIELD_NUMBER: _ClassVar[int]
    EXTRA_FIELD_NUMBER: _ClassVar[int]
    FOOBAR_FIELD_NUMBER: _ClassVar[int]
    name: str
    count_2x: int
    colors: _containers.RepeatedScalarFieldContainer[Color]
    extra: Thing.Extra
    FooBar: str
    def __init__(self, name: _Optional[str] = ..., count_2x: _Optional[int] = ..., colors: _Optional[_Iterable[_Union[Color, str]]] = ..., extra: _Optional[_Union[Thing.Extra, _Mapping]] = ..., FooBar: _Optional[str] = ...) -> None: ...

class OldThings(_message.Message):
    __slots__ = ("thing",)
    THING_FIELD_NUMBER: _ClassVar[int]
    thing: Thing
    def __init__(self, thing: _Optional[_Union[Thing, _Mapping]] = ...) -> None: ...
