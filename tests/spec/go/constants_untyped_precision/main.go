// Constants: arbitrary precision, typed results must be representable.
package p

const huge = 1 << 200
const back = huge >> 198
const small int8 = huge >> 194
const tiny = 1.0 / (1 << 100)

var a int8 = back * 31
var b int8 = back * 32 // ERROR 128 overflows int8
var c = huge / (1 << 190)
var d int = huge // ERROR overflows int
var e = tiny * (1 << 100)
var f uint64 = 1<<64 - 1
var g uint64 = 1 << 64 // ERROR overflows uint64
var h int64 = -1 << 63
var i int64 = 1<<63 - 1 + small - small // ERROR small is int8, constant overflows

func use() {
	v := back
	_ = v
	//  ^ type: int
	w := tiny
	_ = w
	//  ^ type: float64
	_ = huge // ERROR default type int overflows
}
